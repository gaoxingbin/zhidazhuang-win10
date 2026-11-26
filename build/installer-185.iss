#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-185 installer
#endif
#define AppVersion "185.0"
[Setup]
AppId={{81858185-0185-4185-8185-202618580185
AppName=只打庄81858-185
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-185
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-185
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer185
OutputBaseFilename=ZhiDaZhuang81858-B-185-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-185.exe
[Files]
Source: "{#BuildRoot}\dist185\ZhiDaZhuang81858-B-185\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-185"; Filename: "{app}\ZhiDaZhuang81858-B-185.exe"
Name: "{autoprograms}\只打庄81858-185"; Filename: "{app}\ZhiDaZhuang81858-B-185.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-185.exe"; Description: "启动只打庄81858-185"; Flags: postinstall nowait skipifsilent
