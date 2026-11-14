#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-68 installer
#endif
#define AppVersion "68.0"
[Setup]
AppId={{81858068-6868-6868-8068-202611140068}
AppName=只打庄81858-68
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-68
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-68
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer68
OutputBaseFilename=ZhiDaZhuang81858-B-68-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-68.exe
[Files]
Source: "{#BuildRoot}\dist68\ZhiDaZhuang81858-B-68\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-68"; Filename: "{app}\ZhiDaZhuang81858-B-68.exe"
Name: "{autoprograms}\只打庄81858-68"; Filename: "{app}\ZhiDaZhuang81858-B-68.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-68.exe"; Description: "启动只打庄81858-68"; Flags: postinstall nowait skipifsilent
