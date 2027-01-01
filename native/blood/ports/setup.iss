[Setup]
AppName=Bloody TS
AppVersion=0.1.0
AppId=BloodyTS
PrivilegesRequired=lowest
ChangesAssociations=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DefaultDirName={localappdata}\Programs\Bloody TS
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\bloody-ts.exe
SetupIconFile={#Payload}\bloody-ts.ico
OutputBaseFilename=Bloody-TS-Setup-x64
Compression=lzma2
SolidCompression=yes

[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Bloody TS"; Filename: "{app}\bloody-ts.exe"

; Offer Bloody TS in Default Apps without taking over an existing handler.
[Registry]
Root: HKCU; Subkey: "Software\Classes\BloodyTS.Invite"; ValueType: string; ValueData: "URL:Bloody TS invitation"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\BloodyTS.Invite"; ValueType: string; ValueName: "URL Protocol"; ValueData: ""
Root: HKCU; Subkey: "Software\Classes\BloodyTS.Invite\DefaultIcon"; ValueType: string; ValueData: """{app}\bloody-ts.exe"",0"
Root: HKCU; Subkey: "Software\Classes\BloodyTS.Invite\shell\open\command"; ValueType: string; ValueData: """{app}\bloody-ts.exe"" --invite ""%1"""
Root: HKCU; Subkey: "Software\BloodyTS\Capabilities"; ValueType: string; ValueName: "ApplicationDescription"; ValueData: "Open a TeamSpeak invitation in Bloody TS"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\BloodyTS\Capabilities\URLAssociations"; ValueType: string; ValueName: "ts3server"; ValueData: "BloodyTS.Invite"
Root: HKCU; Subkey: "Software\RegisteredApplications"; ValueType: string; ValueName: "Bloody TS"; ValueData: "Software\BloodyTS\Capabilities"; Flags: uninsdeletevalue
