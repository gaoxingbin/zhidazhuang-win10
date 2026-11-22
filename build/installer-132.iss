#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-132 installer
#endif
#define AppVersion "132.0"
[Setup]
AppId={{81858132-0132-4132-8132-202613280132
AppName=只打庄81858-132
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-132
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-132
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer132
OutputBaseFilename=ZhiDaZhuang81858-B-132-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-132.exe
[Files]
Source: "{#BuildRoot}\dist132\ZhiDaZhuang81858-B-132\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-132"; Filename: "{app}\ZhiDaZhuang81858-B-132.exe"
Name: "{autoprograms}\只打庄81858-132"; Filename: "{app}\ZhiDaZhuang81858-B-132.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-132.exe"; Description: "启动只打庄81858-132"; Flags: postinstall nowait skipifsilent
