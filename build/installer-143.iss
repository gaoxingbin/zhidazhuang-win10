#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-143 installer
#endif
#define AppVersion "143.0"
[Setup]
AppId={{81858143-0143-4143-8143-202614380143
AppName=只打庄81858-143
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-143
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-143
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer143
OutputBaseFilename=ZhiDaZhuang81858-B-143-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-143.exe
[Files]
Source: "{#BuildRoot}\dist143\ZhiDaZhuang81858-B-143\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-143"; Filename: "{app}\ZhiDaZhuang81858-B-143.exe"
Name: "{autoprograms}\只打庄81858-143"; Filename: "{app}\ZhiDaZhuang81858-B-143.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-143.exe"; Description: "启动只打庄81858-143"; Flags: postinstall nowait skipifsilent
