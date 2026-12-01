#ifndef BuildRoot
  #error BuildRoot is required for the isolated 81858-B-208 installer
#endif
#define AppVersion "208.0"
[Setup]
AppId={{81858208-0208-4208-8208-202620080208
AppName=只打庄81858-208
AppVersion={#AppVersion}
AppPublisher=只打庄81858
DefaultDirName={localappdata}\Programs\ZhiDaZhuang81858-B-208
UsePreviousAppDir=no
DefaultGroupName=只打庄81858-208
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer208
OutputBaseFilename=ZhiDaZhuang81858-B-208-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\ZhiDaZhuang81858-B-208.exe
[Files]
Source: "{#BuildRoot}\dist208\ZhiDaZhuang81858-B-208\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autodesktop}\只打庄81858-208"; Filename: "{app}\ZhiDaZhuang81858-B-208.exe"
Name: "{autoprograms}\只打庄81858-208"; Filename: "{app}\ZhiDaZhuang81858-B-208.exe"
[Run]
Filename: "{app}\ZhiDaZhuang81858-B-208.exe"; Description: "启动只打庄81858-208"; Flags: postinstall nowait skipifsilent
