#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-240 installer
#endif
#define AppVersion "240.0"
[Setup]
AppId={{81858240-0240-4240-8240-202620080240
AppName=只打庄81858-240
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-240
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-240
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer240
OutputBaseFilename=ZhiDaZhuang81858-B-240-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-240.exe
[Files]
Source: "{#BuildRoot}\dist240\ZhiDaZhuang81858-B-240\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-240"; Filename: "{app}\ZhiDaZhuang81858-B-240.exe"
Name: "{autoprograms}\只打庄81858-240"; Filename: "{app}\ZhiDaZhuang81858-B-240.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-240.exe"; Description: "启动只打庄81858-240"; Flags: postinstall nowait skipifsilent
