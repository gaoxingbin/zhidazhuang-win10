#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-142 installer
#endif
#define AppVersion "142.0"
[Setup]
AppId={{81858142-0142-4142-8142-202614280142
AppName=只打庄81858-142
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-142
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-142
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer142
OutputBaseFilename=ZhiDaZhuang81858-B-142-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-142.exe
[Files]
Source: "{#BuildRoot}\dist142\ZhiDaZhuang81858-B-142\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-142"; Filename: "{app}\ZhiDaZhuang81858-B-142.exe"
Name: "{autoprograms}\只打庄81858-142"; Filename: "{app}\ZhiDaZhuang81858-B-142.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-142.exe"; Description: "启动只打庄81858-142"; Flags: postinstall nowait skipifsilent
