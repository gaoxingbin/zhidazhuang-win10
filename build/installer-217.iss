#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-217 installer
#endif
#define AppVersion "217.0"
[Setup]
AppId={{81858217-0217-4217-8217-202620080217
AppName=只打庄81858-217
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-217
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-217
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer217
OutputBaseFilename=ZhiDaZhuang81858-B-217-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-217.exe
[Files]
Source: "{#BuildRoot}\dist217\ZhiDaZhuang81858-B-217\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-217"; Filename: "{app}\ZhiDaZhuang81858-B-217.exe"
Name: "{autoprograms}\只打庄81858-217"; Filename: "{app}\ZhiDaZhuang81858-B-217.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-217.exe"; Description: "启动只打庄81858-217"; Flags: postinstall nowait skipifsilent
