#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-190 installer
#endif
#define AppVersion "190.0"
[Setup]
AppId={{81858190-0190-4190-8190-202619080190
AppName=只打庄81858-190
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-190
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-190
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer190
OutputBaseFilename=ZhiDaZhuang81858-B-190-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-190.exe
[Files]
Source: "{#BuildRoot}\dist190\ZhiDaZhuang81858-B-190\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-190"; Filename: "{app}\ZhiDaZhuang81858-B-190.exe"
Name: "{autoprograms}\只打庄81858-190"; Filename: "{app}\ZhiDaZhuang81858-B-190.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-190.exe"; Description: "启动只打庄81858-190"; Flags: postinstall nowait skipifsilent
