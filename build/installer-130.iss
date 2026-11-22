#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-130 installer
#endif
#define AppVersion "130.0"
[Setup]
AppId={{81858130-0130-4130-8130-202613080130
AppName=只打庄81858-130
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-130
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-130
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer130
OutputBaseFilename=ZhiDaZhuang81858-B-130-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-130.exe
[Files]
Source: "{#BuildRoot}\dist130\ZhiDaZhuang81858-B-130\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-130"; Filename: "{app}\ZhiDaZhuang81858-B-130.exe"
Name: "{autoprograms}\只打庄81858-130"; Filename: "{app}\ZhiDaZhuang81858-B-130.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-130.exe"; Description: "启动只打庄81858-130"; Flags: postinstall nowait skipifsilent
