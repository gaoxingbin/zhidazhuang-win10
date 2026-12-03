#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-239 installer
#endif
#define AppVersion "239.0"
[Setup]
AppId={{81858239-0239-4239-8239-202620080239
AppName=只打庄81858-239
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-239
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-239
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer239
OutputBaseFilename=ZhiDaZhuang81858-B-239-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-239.exe
[Files]
Source: "{#BuildRoot}\dist239\ZhiDaZhuang81858-B-239\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-239"; Filename: "{app}\ZhiDaZhuang81858-B-239.exe"
Name: "{autoprograms}\只打庄81858-239"; Filename: "{app}\ZhiDaZhuang81858-B-239.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-239.exe"; Description: "启动只打庄81858-239"; Flags: postinstall nowait skipifsilent
