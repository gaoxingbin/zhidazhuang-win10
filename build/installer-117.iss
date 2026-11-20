#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-117 installer
#endif
#define AppVersion "117.0"
[Setup]
AppId={{81858117-0117-4117-8117-202611780117
AppName=只打庄81858-117
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-117
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-117
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer117
OutputBaseFilename=ZhiDaZhuang81858-B-117-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-117.exe
[Files]
Source: "{#BuildRoot}\dist117\ZhiDaZhuang81858-B-117\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-117"; Filename: "{app}\ZhiDaZhuang81858-B-117.exe"
Name: "{autoprograms}\只打庄81858-117"; Filename: "{app}\ZhiDaZhuang81858-B-117.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-117.exe"; Description: "启动只打庄81858-117"; Flags: postinstall nowait skipifsilent
