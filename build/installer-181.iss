#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-181 installer
#endif
#define AppVersion "181.0"
[Setup]
AppId={{81858181-0181-4181-8181-202618180181
AppName=只打庄81858-181
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-181
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-181
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer181
OutputBaseFilename=ZhiDaZhuang81858-B-181-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-181.exe
[Files]
Source: "{#BuildRoot}\dist181\ZhiDaZhuang81858-B-181\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-181"; Filename: "{app}\ZhiDaZhuang81858-B-181.exe"
Name: "{autoprograms}\只打庄81858-181"; Filename: "{app}\ZhiDaZhuang81858-B-181.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-181.exe"; Description: "启动只打庄81858-181"; Flags: postinstall nowait skipifsilent
