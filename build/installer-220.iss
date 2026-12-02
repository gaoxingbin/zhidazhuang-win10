#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-220 installer
#endif
#define AppVersion "220.0"
[Setup]
AppId={{81858220-0220-4220-8220-202620080220
AppName=只打庄81858-220
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-220
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-220
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer220
OutputBaseFilename=ZhiDaZhuang81858-B-220-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-220.exe
[Files]
Source: "{#BuildRoot}\dist220\ZhiDaZhuang81858-B-220\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-220"; Filename: "{app}\ZhiDaZhuang81858-B-220.exe"
Name: "{autoprograms}\只打庄81858-220"; Filename: "{app}\ZhiDaZhuang81858-B-220.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-220.exe"; Description: "启动只打庄81858-220"; Flags: postinstall nowait skipifsilent
