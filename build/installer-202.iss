#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-202 installer
#endif
#define AppVersion "202.0"
[Setup]
AppId={{81858202-0202-4202-8202-202620080202
AppName=只打庄81858-202
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-202
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-202
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer202
OutputBaseFilename=ZhiDaZhuang81858-B-202-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-202.exe
[Files]
Source: "{#BuildRoot}\dist202\ZhiDaZhuang81858-B-202\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-202"; Filename: "{app}\ZhiDaZhuang81858-B-202.exe"
Name: "{autoprograms}\只打庄81858-202"; Filename: "{app}\ZhiDaZhuang81858-B-202.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-202.exe"; Description: "启动只打庄81858-202"; Flags: postinstall nowait skipifsilent
