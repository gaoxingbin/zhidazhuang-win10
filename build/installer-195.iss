#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-195 installer
#endif
#define AppVersion "195.0"
[Setup]
AppId={{81858195-0195-4195-8195-202619580195
AppName=只打庄81858-195
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-195
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-195
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer195
OutputBaseFilename=ZhiDaZhuang81858-B-195-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-195.exe
[Files]
Source: "{#BuildRoot}\dist195\ZhiDaZhuang81858-B-195\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-195"; Filename: "{app}\ZhiDaZhuang81858-B-195.exe"
Name: "{autoprograms}\只打庄81858-195"; Filename: "{app}\ZhiDaZhuang81858-B-195.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-195.exe"; Description: "启动只打庄81858-195"; Flags: postinstall nowait skipifsilent
