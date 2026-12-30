Name:           sonivox
Version:        4.0.2
Release:        %{autorelease}
Summary:        Fork of the AOSP 'platform_external_sonivox' to use out of Android

# migrated to SPDX
License:        Apache-2.0
URL:            https://github.com/EmbeddedSynth/sonivox
Source0:        %{url}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  fluid-soundfont-gm
BuildRequires:  gcc-c++
BuildRequires:  pandoc-cli

BuildRequires:  gtest-devel
BuildRequires:  zlib-devel

%description
This is a Wave Table synthesizer, not using external soundfont files but
embedded samples instead. It is also a real time GM synthesizer.

It consumes very little resources, so it may be indicated in projects for small
embedded devices. There is neither MIDI input nor Audio output facilities
included in the library. You need to provide your own input/output.

%package devel
Summary:        Development package for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Header files and libraries for %{name}.

%package tools
Summary:        Synthesizer tools
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description tools
This package contains sonivoxrender, which can be used to
render standard MIDI files into raw PCM audio.

%prep
%autosetup

# Contrary to upstream, we *do* want build-ids.
sed -e '/LINKER:--build-id=none/d' -i CMakeLists.txt

# A soundfont is required for testing.
mkdir temp
ln -s /usr/share/soundfonts/FluidR3_GM.sf2 temp/soundfont.dls


%build
export TEMP="$(pwd)/temp/"
%cmake \
	-DBUILD_APPLICATION=TRUE \
	-DBUILD_MANPAGE=TRUE \
	-DBUILD_TESTING=TRUE \
	-DSOUNDFONT_TEST=TRUE
%cmake_build


%install
%cmake_install


%check
export TEMP="$(pwd)/temp/"
%ctest


%files
%license LICENSE
%doc README.md
%{_libdir}/lib%{name}.so.4*

%files devel
%{_includedir}/%{name}
%{_libdir}/lib%{name}.so
%{_libdir}/pkgconfig/%{name}.pc
%{_libdir}/cmake/%{name}

%files tools
%{_bindir}/%{name}render
%{_mandir}/man1/%{name}render.1*

%changelog
%autochangelog
