#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-192 installer
#endif
#define AppVersion "192.0"
[Setup]
AppId={{81858192-0192-4192-8192-202619280192
AppName=只打庄81858-192
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-192
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-192
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer192
OutputBaseFilename=ZhiDaZhuang81858-B-192-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-192.exe
[Files]
Source: "{#BuildRoot}\dist192\ZhiDaZhuang81858-B-192\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-192"; Filename: "{app}\ZhiDaZhuang81858-B-192.exe"
Name: "{autoprograms}\只打庄81858-192"; Filename: "{app}\ZhiDaZhuang81858-B-192.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-192.exe"; Description: "启动只打庄81858-192"; Flags: postinstall nowait skipifsilent
