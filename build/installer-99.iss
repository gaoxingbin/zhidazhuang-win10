#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-99 installer
#endif
#define AppVersion "99.0"
[Setup]
AppId={{81859999-9999-4099-9999-202611170099
AppName=只打庄81858-99
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-99
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-99
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer99
OutputBaseFilename=ZhiDaZhuang81858-B-99-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-99.exe
[Files]
Source: "{#BuildRoot}\dist99\ZhiDaZhuang81858-B-99\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-99"; Filename: "{app}\ZhiDaZhuang81858-B-99.exe"
Name: "{autoprograms}\只打庄81858-99"; Filename: "{app}\ZhiDaZhuang81858-B-99.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-99.exe"; Description: "启动只打庄81858-99"; Flags: postinstall nowait skipifsilent
