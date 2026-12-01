Name:           perl-Audio-Scan
Version:        1.14
Release:        %{autorelease}
Summary:        Fast C metadata and tag reader for all common audio file formats
URL:            https://metacpan.org/dist/Audio-Scan
Source0:        https://cpan.metacpan.org/authors/id/E/EL/ELBRUS/Audio-Scan-%{version}.tar.gz
License:        GPL-2.0-or-later AND BSD-2-Clause AND BSD-3-Clause AND MIT AND SSH-OpenSSH AND Zlib

# Contains code derived from libmpcdec/streaminfo.c
Provides:       bundled(libmpcdec)

BuildRequires:  /usr/bin/chmod
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl(Digest::MD5)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(ExtUtils::MakeMaker::CPANfile)
BuildRequires:  perl(FindBin)
BuildRequires:  perl(Test::More)
BuildRequires:  perl(Test::Warn)
BuildRequires:  perl(XSLoader)
BuildRequires:  perl(constant)
BuildRequires:  perl(strict)
BuildRequires:  perl-devel
BuildRequires:  perl-generators
BuildRequires:  perl-interpreter
BuildRequires:  zlib-devel

%{?perl_default_filter}

%description
Audio::Scan is a C-based scanner for audio file metadata and tag
information. It currently supports MP3, MP4, Ogg Vorbis, FLAC, ASF, WAV,
AIFF, Musepack, Monkey's Audio, and WavPack.


%prep
%autosetup -p1 -n Audio-Scan-%{version}


%build
perl Makefile.PL INSTALLDIRS=vendor NO_PACKLIST=1 NO_PERLLOCAL=1 OPTIMIZE="$RPM_OPT_FLAGS"
%{make_build}


%install
%{make_install}
find $RPM_BUILD_ROOT -type f -name '*.bs' -a -size 0 -delete
%{_fixperms} $RPM_BUILD_ROOT/*


%check
make test


%files
%license COPYING
%license COPYING.ape
%license COPYING.buffer
%license COPYING.mpc
%license COPYING.pinttypes
%license COPYING.pstdint
%doc Changes
%doc README.md
%dir %{perl_vendorarch}/Audio
%{perl_vendorarch}/Audio/Scan.pm
%dir %{perl_vendorarch}/auto/Audio
%{perl_vendorarch}/auto/Audio/Scan/Scan.so
%{_mandir}/man3/Audio::Scan.3pm*


%changelog
%{autochangelog}
