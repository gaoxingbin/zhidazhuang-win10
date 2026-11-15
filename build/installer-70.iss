#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-70 installer
#endif
#define AppVersion "70.0"
[Setup]
AppId={{81858070-7070-4070-8070-202611140070}
AppName=只打庄81858-70
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-70
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-70
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer70
OutputBaseFilename=ZhiDaZhuang81858-B-70-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-70.exe
[Files]
Source: "{#BuildRoot}\dist70\ZhiDaZhuang81858-B-70\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-70"; Filename: "{app}\ZhiDaZhuang81858-B-70.exe"
Name: "{autoprograms}\只打庄81858-70"; Filename: "{app}\ZhiDaZhuang81858-B-70.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-70.exe"; Description: "启动只打庄81858-70"; Flags: postinstall nowait skipifsilent
