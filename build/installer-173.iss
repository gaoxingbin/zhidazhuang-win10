#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-173 installer
#endif
#define AppVersion "173.0"
[Setup]
AppId={{81858173-0173-4173-8173-202617380173
AppName=只打庄81858-173
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-173
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-173
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer173
OutputBaseFilename=ZhiDaZhuang81858-B-173-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-173.exe
[Files]
Source: "{#BuildRoot}\dist173\ZhiDaZhuang81858-B-173\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-173"; Filename: "{app}\ZhiDaZhuang81858-B-173.exe"
Name: "{autoprograms}\只打庄81858-173"; Filename: "{app}\ZhiDaZhuang81858-B-173.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-173.exe"; Description: "启动只打庄81858-173"; Flags: postinstall nowait skipifsilent
