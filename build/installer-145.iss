#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-145 installer
#endif
#define AppVersion "145.0"
[Setup]
AppId={{81858145-0145-4145-8145-202614580145
AppName=只打庄81858-145
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-145
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-145
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer145
OutputBaseFilename=ZhiDaZhuang81858-B-145-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-145.exe
[Files]
Source: "{#BuildRoot}\dist145\ZhiDaZhuang81858-B-145\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-145"; Filename: "{app}\ZhiDaZhuang81858-B-145.exe"
Name: "{autoprograms}\只打庄81858-145"; Filename: "{app}\ZhiDaZhuang81858-B-145.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-145.exe"; Description: "启动只打庄81858-145"; Flags: postinstall nowait skipifsilent
