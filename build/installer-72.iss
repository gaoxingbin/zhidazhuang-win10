#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-72 installer
#endif
#define AppVersion "72.0"
[Setup]
AppId={{81858072-7272-4072-8072-202611140072}
AppName=只打庄81858-72
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-72
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-72
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer72
OutputBaseFilename=ZhiDaZhuang81858-B-72-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-72.exe
[Files]
Source: "{#BuildRoot}\dist72\ZhiDaZhuang81858-B-72\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-72"; Filename: "{app}\ZhiDaZhuang81858-B-72.exe"
Name: "{autoprograms}\只打庄81858-72"; Filename: "{app}\ZhiDaZhuang81858-B-72.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-72.exe"; Description: "启动只打庄81858-72"; Flags: postinstall nowait skipifsilent
