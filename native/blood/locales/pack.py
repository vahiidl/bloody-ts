"""Compile the UI and both desktop integrations from the same UTF-8 catalogue."""
import argparse, base64, json, pathlib, re, sys, unicodedata, zlib

# Running the packer during a native build should leave the source tree clean.
if __name__ == '__main__':
    sys.dont_write_bytecode = True
from aliases import ALIASES

here = pathlib.Path(__file__).resolve().parent
app = here.parent
plugin = app.parents[1] / "integrations/omarchy/i18n"
slot = re.compile(r'{[a-z][a-z0-9_]*}')
comment = 'Unofficial client for TeamSpeak servers'

def check(s):
    if not s or any(unicodedata.category(c) in ('Cc','Cs') or c in '\u2028\u2029\ufffd' or '\u202a' <= c <= '\u202e' or '\u2066' <= c <= '\u2069' for c in s):
        raise ValueError(f'empty or invalid text: {s!r}')
    if set(slot.sub('', s)) & set('{}'):
        raise ValueError(f'invalid placeholder: {s}')
    return sorted(slot.findall(s))

def load(path):
    table = {}
    for n,line in enumerate(path.read_bytes().decode("utf-8").replace("\r\n","\n").split('\n'),1):
        if not line or line.startswith('# '): continue
        key, sep, value = line.partition('\t')
        if not sep or key in table:
            raise ValueError(f'{path}:{n}: missing tab or duplicate {key}')
        if check(key)!=check(value):
            raise ValueError(f'{path}:{n}: placeholders differ for {key}')
        table[key] = value
    return table

# Whole-number CLDR forms used by counted(). Keep "other" as the fallback
# even where whole numbers never select it (e.g. Polish).
EXTRA = {
    'zero two few many': 'ar cy',
    'two few many': 'ga mt',
    'two few': 'sl',
    'few many': 'pl ru uk',
    'few': 'cs hr lt ro sk sr',
    'zero': 'lv',
    'many': 'ca es fr it pt',
}
LIMITS = {'@name': 24, 'Retry': 16, 'System': 16, 'Dark': 16, 'Light': 16,
          'Default': 20, 'Compact': 20, 'Same as system': 27, 'Add': 16,
          'Remove': 16, 'Try again': 16, 'Open': 16, 'Connect': 16}

def categories(code):
    primary = code.split('-')[0]
    if primary in ('zh','ja','ko','th','vi'):
        return ['other']
    extra = next((k.split() for k,v in EXTRA.items() if primary in v.split()), [])
    return ['one', *extra, 'other']

def required(base, code):
    return {f"{key[:-5]}{form}" for key in base if key.endswith(" @other")
            for form in categories(code)} | {k for k in base if " @" not in k}

def columns(value):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1
               for c in value if not unicodedata.combining(c) and c not in '\u200c\u200d')

def inspect_file(path, base):
    code = path.stem
    errors, warnings, table = [], [], {}
    if not re.fullmatch('[a-z]{2,3}(-[A-Z]{2})?',code) or code == 'qps':
        errors.append('use a language filename such as pl.txt or pt-PT.txt')
    expected = required(base, code)
    for n,line in enumerate(path.read_bytes().decode('utf-8').replace('\r\n','\n').split('\n'),1):
        if not line or line.startswith('# '): continue
        key, sep, value = line.partition('\t')
        prefix = f'{n}: {key!r}'
        if not sep or key in table:
            errors.append(f'{prefix}: missing tab or duplicate')
            continue
        table[key] = value
        if key not in expected:
            stem = key.split(' @')[0]
            if stem+' @other' in base or (' @' in key and stem in base):
                errors.append(f'{prefix}: wrong plural (forms for {code}: {", ".join(categories(code))})')
            else:
                errors.append(f'{prefix}: unknown key')
        try:
            if check(key) != check(value):
                errors.append(f'{prefix}: wrong placeholder, expected {slot.findall(key)}')
        except ValueError as error:
            errors.append(f'{prefix}: {error}')
        budget = LIMITS.get(key)
        if budget and columns(value)>budget:
            warnings.append(f'{prefix}: over-long ({columns(value)} columns, aim for {budget})')
    for key in sorted(expected-table.keys()):
        warnings.append(f'missing {key}')
    if '@name' not in table:
        errors.append('missing language name (@name)')
    return table, errors, warnings

def read_locale(path, base, standalone=False):
    lang, errors, warnings = inspect_file(path,base)
    for message in errors: print(f'{path}: {message}',file=sys.stderr)
    for message in warnings: print(f'warning: {path.name}: {message}',file=sys.stderr)
    if errors or (standalone and warnings):
        raise ValueError(f'{path.name}: {len(errors)} errors, {len(warnings)} warnings')
    return lang

def pseudo(s):
    def stretch(m):
        w = m.group()
        return w.translate(str.maketrans('aeiouAEIOU','áëïõüÁËÏÕÜ'))+'ë'*round(len(w)*.45)
    return ''.join(t if slot.fullmatch(t) else re.sub('[a-zA-Z]+',stretch,t)
                   for t in re.split('('+slot.pattern+')',s))

def literal(s):
    return json.dumps(s,ensure_ascii=False).replace('$','\\$')

def emit(path,s,verify):
    if path.exists() and path.read_text()==s:return
    if verify:raise ValueError(f'{path} needs regeneration')
    path.write_text(s)

def compile_all(verify=False):
    base = load(here/'en.txt')
    # A literal source phrase must have a row, even before anyone translates it.
    for source in sorted(app.glob('*.blood')):
        if 'test' in source.name or source.name.startswith('l10n_data'):continue
        text=source.read_text()
        for key in re.findall(r'\b(?:tr|phrase|unit_value)\([\w.]+,\s*"([^"\n]+)"',text):
            if ALIASES.get(key,key) not in base: raise ValueError(f'{source.name}: missing English key {key}')
        for one,many in re.findall(r'\bcounted(?:_fields)?\([\w.]+,[^,]+,"([^"]+)","([^"]+)"(?=,|\))',text):
            if base.get(many+' @one') != one or base.get(many+' @other') != many:
                raise ValueError(f'{source.name}: plural forms differ for {many}')
    languages = {'en':base}
    for path in sorted(here.glob('*.txt'),key=lambda p:p.stem):
        if path.stem=='en':continue
        lang = read_locale(path,base)
        primary = path.stem.split('-')[0]
        languages[path.stem]={**languages.get(primary,{}),**lang}
    bar=json.loads((plugin/'en.json').read_text())
    desktop=(app/'bloody-ts.desktop').read_text()
    desktop=re.sub(r'^Comment\[.*?\]=.*\n','',desktop,flags=re.M)
    comments=['Comment='+comment]
    for code,lang in languages.items():
        if code=='en':continue
        if comment in lang:comments.append(f"Comment[{code.replace('-','_')}]={lang[comment]}")
        data={k:lang.get(v,v) for k,v in bar.items() if isinstance(v,str)}
        data['unread'] = {}
        for form in categories(code):
            default = bar['unread'].get(form,bar['unread']['other'])
            data['unread'][form] = lang.get('{count} unread messages @'+form,default).replace('{count}','%1')
        emit(plugin/(code+'.json'),json.dumps(data,ensure_ascii=False,indent=2)+'\n',verify)
    emit(app/'bloody-ts.desktop',desktop.replace(comments[0],'\n'.join(comments)),verify)
    def array(key,values):
        return f'priv const {key}:[str;{len(values)}] = ['+', '.join(map(literal,values))+']\n'
    s='namespace bloody_ts\n// Generated by locales/pack.py. Edit locales/*.txt.\n'
    # The selector is in autonym order, independent of the build host's locale.
    def name_order(item):
        name=unicodedata.normalize("NFKD",item[1]["@name"].casefold())
        return ''.join(ch for ch in name if not unicodedata.combining(ch))
    languages=dict(sorted(languages.items(),key=name_order))
    # Layout queries run without the native Unicode service. Include the
    # simple lower-case pairs used in translated labels and their queries.
    letters = set(''.join(v for table in languages.values() for v in table.values()))
    pairs = {ord(c):ord(c.lower()[0]) for c in ''.join(letters).upper() if c!=c.lower()}
    pairs[ord('ı')]=ord('i')
    s+='priv fn label_case(c:u32) -> u32 {\n    match c {\n'
    s+=''.join(f'        {k} => {v},\n' for k,v in sorted(pairs.items()))
    s+='        _ => c\n    }\n}\n'
    s+=array('LOCALE_IDS',list(languages))
    s+=array('LOCALE_NAMES',[lang['@name'] for lang in languages.values()])
    languages['qps']={k:pseudo(v) for k,v in base.items()}
    for code,lang in languages.items():
        # Context keys can differ from their displayed English spelling.
        # A partial translation must never show the context suffix.
        lang = {**{k:v for k,v in base.items() if k != v and " @" not in k and k != "@name"}, **lang}
        for previous,key in ALIASES.items():
            value = lang.get(key,base[key])
            if previous == key + '…':
                value += '…'
            lang[previous] = value
        languages[code] = {k:v for k,v in lang.items() if v!=k and k!='@name'}
    # Store a shared key column once, with blanks for English fallbacks.
    # English needs only the short list of aliases and source plurals.
    keys = list(dict.fromkeys(k for lang in languages.values() for k in lang))
    def packed(value):
        data = base64.b64encode(zlib.compress(value.encode(), 9)).decode('ascii')
        return f'unpack_catalogue("{data}")'
    key_column='\n'.join(keys)
    s+='priv fn catalogue_keys(english:bool) -> str needs {Native} {\n    if english {'
    s+=literal('\n'.join(languages['en']))+'} else {'+packed(key_column)+'}\n}\n'
    # English is a tiny fast path. Inflate just the single selected locale.
    capacity = max(sum(len(v.encode()) for v in table.values()) + len(keys)
                   for table in languages.values())
    s+=f'priv const CATALOGUE_BYTES:u64 = {max(capacity,len(key_column.encode()))}\n'
    s+='priv fn catalogue(code:str) -> str needs {Native} {\n    match code {\n'
    for code,lang in languages.items():
        data='\n'.join(lang.values() if code=='en' else (lang.get(k,'') for k in keys))
        value=literal(data) if code=='en' else packed(data)
        s+=f'        "{code}" => {value},\n'
    s+='        _ => ""\n    }\n}\n'
    emit(app/'l10n_data.blood',s,verify)
    print(f'{len(base)-1} texts, {sum(len(s.split()) for s in base.values())-1} English words')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--check',action='store_true')
    args.add_argument('--file', type=pathlib.Path, help='check a translation against English without building')
    options=args.parse_args()
    try:
        if options.file:
            table=read_locale(options.file,load(here/'en.txt'),True)
            print(f'{options.file.name}: {len(table)-1} texts, OK')
        else:
            compile_all(options.check)
    except (OSError,ValueError) as error:
        sys.exit(str(error))
