[Setup]
AppName=Bloody TS
AppVersion=0.1.0
AppId=BloodyTS
PrivilegesRequired=lowest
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
