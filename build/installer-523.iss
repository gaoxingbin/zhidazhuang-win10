#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-523 installer
#endif
#define AppVersion "523.0"
[Setup]
AppId={{81858523-0523-4523-8523-202620080523
AppName=只打庄81858-523
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-523
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-523
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer523
OutputBaseFilename=ZhiDaZhuang81858-523-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-523.exe
[Files]
Source: "{#BuildRoot}\dist523\ZhiDaZhuang81858-523\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-523"; Filename: "{app}\ZhiDaZhuang81858-523.exe"
Name: "{autoprograms}\只打庄81858-523"; Filename: "{app}\ZhiDaZhuang81858-523.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-523.exe"; Description: "启动只打庄81858-523"; Flags: postinstall nowait skipifsilent
