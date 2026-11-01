#ifndef BuildRoot
 #error BuildRoot required
#endif
#ifndef Direction
 #define Direction "B"
#endif
#if Direction == "P"
 #define EditionName "只打闲81858-B"
 #define Identity "C27E8185-4858-4300-9523-202610301802"
#else
 #define EditionName "只打庄81858-18"
 #define Identity "C27E8185-4858-4300-9523-202610301801"
#endif
[Setup]
AppId={{{#Identity}}
AppName={#EditionName}
AppVerName={#EditionName}
UninstallDisplayName={#EditionName}
AppVersion=0.18
DefaultDirName={localappdata}\Programs\81858-{#Direction}-18
UsePreviousAppDir=no
DefaultGroupName={#EditionName}
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64
OutputDir={#BuildRoot}\installer
OutputBaseFilename={#EditionName}-Setup
Compression=lzma2
SolidCompression=yes
CloseApplications=no
UninstallDisplayIcon={app}\81858.exe
[Files]
Source: "{#BuildRoot}\dist\81858\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[InstallDelete]
#if Direction == "P"
Type: files; Name: "{autodesktop}\只打闲81858-18.lnk"
Type: files; Name: "{autoprograms}\只打闲81858-18.lnk"
#endif
[Icons]
Name: "{autodesktop}\{#EditionName}"; Filename: "{app}\81858.exe"
Name: "{autoprograms}\{#EditionName}"; Filename: "{app}\81858.exe"
[Run]
Filename: "{app}\81858.exe"; Description: "启动{#EditionName}"; Flags: postinstall nowait skipifsilent
