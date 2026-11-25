#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-161 installer
#endif
#define AppVersion "161.0"
[Setup]
AppId={{81858161-0161-4161-8161-202616180161
AppName=只打庄81858-161
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-161
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-161
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer161
OutputBaseFilename=ZhiDaZhuang81858-B-161-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-161.exe
[Files]
Source: "{#BuildRoot}\dist161\ZhiDaZhuang81858-B-161\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-161"; Filename: "{app}\ZhiDaZhuang81858-B-161.exe"
Name: "{autoprograms}\只打庄81858-161"; Filename: "{app}\ZhiDaZhuang81858-B-161.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-161.exe"; Description: "启动只打庄81858-161"; Flags: postinstall nowait skipifsilent
