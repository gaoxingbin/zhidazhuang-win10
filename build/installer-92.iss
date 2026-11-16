#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-92 installer
#endif
#define AppVersion "92.0"
[Setup]
AppId={{81859292-9292-4092-9292-202611160092
AppName=只打庄81858-92
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-92
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-92
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer92
OutputBaseFilename=ZhiDaZhuang81858-B-92-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-92.exe
[Files]
Source: "{#BuildRoot}\dist92\ZhiDaZhuang81858-B-92\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-92"; Filename: "{app}\ZhiDaZhuang81858-B-92.exe"
Name: "{autoprograms}\只打庄81858-92"; Filename: "{app}\ZhiDaZhuang81858-B-92.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-92.exe"; Description: "启动只打庄81858-92"; Flags: postinstall nowait skipifsilent
