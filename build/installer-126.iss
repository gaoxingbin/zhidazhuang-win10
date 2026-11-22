#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-126 installer
#endif
#define AppVersion "126.0"
[Setup]
AppId={{81858126-0126-4126-8126-202612680126
AppName=只打庄81858-126
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-126
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-126
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer126
OutputBaseFilename=ZhiDaZhuang81858-B-126-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-126.exe
[Files]
Source: "{#BuildRoot}\dist126\ZhiDaZhuang81858-B-126\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-126"; Filename: "{app}\ZhiDaZhuang81858-B-126.exe"
Name: "{autoprograms}\只打庄81858-126"; Filename: "{app}\ZhiDaZhuang81858-B-126.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-126.exe"; Description: "启动只打庄81858-126"; Flags: postinstall nowait skipifsilent
