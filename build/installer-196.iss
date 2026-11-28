#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-196 installer
#endif
#define AppVersion "196.0"
[Setup]
AppId={{81858196-0196-4196-8196-202619680196
AppName=只打庄81858-196
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-196
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-196
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer196
OutputBaseFilename=ZhiDaZhuang81858-B-196-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-196.exe
[Files]
Source: "{#BuildRoot}\dist196\ZhiDaZhuang81858-B-196\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-196"; Filename: "{app}\ZhiDaZhuang81858-B-196.exe"
Name: "{autoprograms}\只打庄81858-196"; Filename: "{app}\ZhiDaZhuang81858-B-196.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-196.exe"; Description: "启动只打庄81858-196"; Flags: postinstall nowait skipifsilent
