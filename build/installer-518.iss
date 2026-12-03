#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-518 installer
#endif
#define AppVersion "518.0"
[Setup]
AppId={{81858518-0518-4518-8518-202620080518
AppName=只打庄81858-518
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-518
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-518
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer518
OutputBaseFilename=ZhiDaZhuang81858-518-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-518.exe
[Files]
Source: "{#BuildRoot}\dist518\ZhiDaZhuang81858-518\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-518"; Filename: "{app}\ZhiDaZhuang81858-518.exe"
Name: "{autoprograms}\只打庄81858-518"; Filename: "{app}\ZhiDaZhuang81858-518.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-518.exe"; Description: "启动只打庄81858-518"; Flags: postinstall nowait skipifsilent
