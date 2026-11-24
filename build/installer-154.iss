#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-154 installer
#endif
#define AppVersion "154.0"
[Setup]
AppId={{81858154-0154-4154-8154-202615480154
AppName=只打庄81858-154
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-154
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-154
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer154
OutputBaseFilename=ZhiDaZhuang81858-B-154-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-154.exe
[Files]
Source: "{#BuildRoot}\dist154\ZhiDaZhuang81858-B-154\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-154"; Filename: "{app}\ZhiDaZhuang81858-B-154.exe"
Name: "{autoprograms}\只打庄81858-154"; Filename: "{app}\ZhiDaZhuang81858-B-154.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-154.exe"; Description: "启动只打庄81858-154"; Flags: postinstall nowait skipifsilent
