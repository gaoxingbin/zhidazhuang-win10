#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-175 installer
#endif
#define AppVersion "175.0"
[Setup]
AppId={{81858175-0175-4175-8175-202617580175
AppName=只打庄81858-175
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-175
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-175
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer175
OutputBaseFilename=ZhiDaZhuang81858-B-175-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-175.exe
[Files]
Source: "{#BuildRoot}\dist175\ZhiDaZhuang81858-B-175\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-175"; Filename: "{app}\ZhiDaZhuang81858-B-175.exe"
Name: "{autoprograms}\只打庄81858-175"; Filename: "{app}\ZhiDaZhuang81858-B-175.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-175.exe"; Description: "启动只打庄81858-175"; Flags: postinstall nowait skipifsilent
