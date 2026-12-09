%bcond ctest 1

Name:           dr_mp3
Version:        0.7.4
Epoch:          1
Release:        %autorelease
Summary:        MP3 audio decoder

URL:            https://github.com/mackron/dr_libs
# See LICENSE. Note also that external/fs/ is a copy of
# https://github.com/mackron/fs, with the same (Unlicense OR MIT-0) license
# terms. We don’t treat it as a bundled dependency because it is used only for
# testing and does not contribute to the contents of the binary RPMs.
License:        Unlicense OR MIT-0
Source:         %{url}/archive/mp3-%{version}/dr_libs-mp3-%{version}.tar.gz

BuildSystem:    cmake
BuildOption(conf): -DDR_LIBS_BUILD_TESTS:BOOL=%{with ctest}
BuildOption(conf): -DDR_LIBS_NO_FLAC:BOOL=ON
BuildOption(conf): -DDR_LIBS_NO_WAV:BOOL=ON

BuildRequires:  gcc-c++

%if %{with ctest}
# The build system needs to find all test dependencies, even those that might
# not be used for testing this particular library.
BuildRequires:  cmake(ogg)
BuildRequires:  cmake(flac)
BuildRequires:  pkgconfig(sndfile)
BuildRequires:  pkgconfig(libmpg123)
%endif

# Header-only library
%global debug_package %{nil}

%global common_description %{expand:
MP3 audio decoder. Based off minimp3 (https://github.com/lieff/minimp3).}

%description %{common_description}


%package -n dr_mp3-devel
Summary:        %{summary}

BuildArch:      noarch

# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_packaging_header_only_libraries
Provides:       dr_mp3-static = %{epoch}:%{version}-%{release}

%description -n dr_mp3-devel %{common_description}


%install
# There are no install targets in CMakeLists.txt, so %%cmake_install would do
# nothing. We install manually instead:
install -D --preserve-timestamps --mode=0644 \
    --target='%{buildroot}%{_includedir}' dr_mp3.h


%files -n dr_mp3-devel
%license LICENSE
%doc README.md
%{_includedir}/dr_mp3.h


%changelog
%autochangelog
