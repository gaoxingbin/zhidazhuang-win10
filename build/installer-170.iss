#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-170 installer
#endif
#define AppVersion "170.0"
[Setup]
AppId={{81858170-0170-4170-8170-202617080170
AppName=只打庄81858-170
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-170
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-170
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer170
OutputBaseFilename=ZhiDaZhuang81858-B-170-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-170.exe
[Files]
Source: "{#BuildRoot}\dist170\ZhiDaZhuang81858-B-170\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-170"; Filename: "{app}\ZhiDaZhuang81858-B-170.exe"
Name: "{autoprograms}\只打庄81858-170"; Filename: "{app}\ZhiDaZhuang81858-B-170.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-170.exe"; Description: "启动只打庄81858-170"; Flags: postinstall nowait skipifsilent
