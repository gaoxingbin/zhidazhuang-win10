#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-88 installer
#endif
#define AppVersion "88.0"
[Setup]
AppId={{81858888-8888-4088-8888-202611160088
AppName=只打庄81858-88
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-88
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-88
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer88
OutputBaseFilename=ZhiDaZhuang81858-B-88-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-88.exe
[Files]
Source: "{#BuildRoot}\dist88\ZhiDaZhuang81858-B-88\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-88"; Filename: "{app}\ZhiDaZhuang81858-B-88.exe"
Name: "{autoprograms}\只打庄81858-88"; Filename: "{app}\ZhiDaZhuang81858-B-88.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-88.exe"; Description: "启动只打庄81858-88"; Flags: postinstall nowait skipifsilent
