#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-201 installer
#endif
#define AppVersion "201.0"
[Setup]
AppId={{81858201-0201-4201-8201-202620080201
AppName=只打庄81858-201
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-201
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-201
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer201
OutputBaseFilename=ZhiDaZhuang81858-B-201-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-201.exe
[Files]
Source: "{#BuildRoot}\dist201\ZhiDaZhuang81858-B-201\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-201"; Filename: "{app}\ZhiDaZhuang81858-B-201.exe"
Name: "{autoprograms}\只打庄81858-201"; Filename: "{app}\ZhiDaZhuang81858-B-201.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-201.exe"; Description: "启动只打庄81858-201"; Flags: postinstall nowait skipifsilent
