#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-214 installer
#endif
#define AppVersion "214.0"
[Setup]
AppId={{81858214-0214-4214-8214-202620080214
AppName=只打庄81858-214
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-214
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-214
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer214
OutputBaseFilename=ZhiDaZhuang81858-B-214-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-214.exe
[Files]
Source: "{#BuildRoot}\dist214\ZhiDaZhuang81858-B-214\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-214"; Filename: "{app}\ZhiDaZhuang81858-B-214.exe"
Name: "{autoprograms}\只打庄81858-214"; Filename: "{app}\ZhiDaZhuang81858-B-214.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-214.exe"; Description: "启动只打庄81858-214"; Flags: postinstall nowait skipifsilent
