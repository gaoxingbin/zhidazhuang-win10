#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-69 installer
#endif
#define AppVersion "69.0"
[Setup]
AppId={{81858069-6969-6969-8069-202611140069}
AppName=只打庄81858-69
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-69
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-69
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer69
OutputBaseFilename=ZhiDaZhuang81858-B-69-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-69.exe
[Files]
Source: "{#BuildRoot}\dist69\ZhiDaZhuang81858-B-69\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-69"; Filename: "{app}\ZhiDaZhuang81858-B-69.exe"
Name: "{autoprograms}\只打庄81858-69"; Filename: "{app}\ZhiDaZhuang81858-B-69.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-69.exe"; Description: "启动只打庄81858-69"; Flags: postinstall nowait skipifsilent
