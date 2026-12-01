#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-212 installer
#endif
#define AppVersion "212.0"
[Setup]
AppId={{81858212-0212-4212-8212-202620080212
AppName=只打庄81858-212
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-212
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-212
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer212
OutputBaseFilename=ZhiDaZhuang81858-B-212-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-212.exe
[Files]
Source: "{#BuildRoot}\dist212\ZhiDaZhuang81858-B-212\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-212"; Filename: "{app}\ZhiDaZhuang81858-B-212.exe"
Name: "{autoprograms}\只打庄81858-212"; Filename: "{app}\ZhiDaZhuang81858-B-212.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-212.exe"; Description: "启动只打庄81858-212"; Flags: postinstall nowait skipifsilent
