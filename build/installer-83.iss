#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-83 installer
#endif
#define AppVersion "83.0"
[Setup]
AppId={{81858383-8383-4083-8383-202611150083
AppName=只打庄81858-83
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-83
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-83
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer83
OutputBaseFilename=ZhiDaZhuang81858-B-83-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-83.exe
[Files]
Source: "{#BuildRoot}\dist83\ZhiDaZhuang81858-B-83\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-83"; Filename: "{app}\ZhiDaZhuang81858-B-83.exe"
Name: "{autoprograms}\只打庄81858-83"; Filename: "{app}\ZhiDaZhuang81858-B-83.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-83.exe"; Description: "启动只打庄81858-83"; Flags: postinstall nowait skipifsilent
