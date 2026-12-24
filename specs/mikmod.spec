Name:		mikmod
Version:	3.2.10
Release:	%autorelease
Summary:	Console music module player

License:	GPL-2.0-or-later
URL:		https://mikmod.sourceforge.net
Source:		https://downloads.sourceforge.net/mikmod/%{name}-%{version}.tar.gz

BuildRequires:	cmake
BuildRequires:	gcc
BuildRequires:	ncurses-devel
BuildRequires:	libmikmod-devel
# modules in zip archives
Recommends:	unzip

%description
MikMod is one of the best and most well known MOD music file players for
UNIX-like systems. This particular distribution is intended to compile fairly
painlessly in a Linux environment. MikMod plays through PulseAudio, ALSA or
OSS, and will also write .wav files. Supported file formats include MOD, STM,
S3M, MTM, XM, ULT, and IT. The player uses ncurses for console output and
supports transparent loading from gzip/bzip2/zip archives and the 
loading/saving of playlists.

Install the mikmod package if you need a MOD music file player.

%prep
%autosetup

%conf
%cmake

%build
%cmake_build

%install
%cmake_install

%files
%license COPYING
%doc AUTHORS NEWS README
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_mandir}/man1/%{name}.1*

%changelog
%autochangelog
