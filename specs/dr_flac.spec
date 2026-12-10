%bcond ctest 1

Name:           dr_flac
Version:        0.13.4
Epoch:          1
Release:        %autorelease
Summary:        FLAC audio decoder

URL:            https://github.com/mackron/dr_libs
# See LICENSE. Note also that external/fs/ is a copy of
# https://github.com/mackron/fs, with the same (Unlicense OR MIT-0) license
# terms. We don’t treat it as a bundled dependency because it is used only for
# testing and does not contribute to the contents of the binary RPMs.
License:        Unlicense OR MIT-0
Source:         %{url}/archive/flac-%{version}/dr_libs-flac-%{version}.tar.gz

BuildSystem:    cmake
BuildOption(conf): -DDR_LIBS_BUILD_TESTS:BOOL=%{with ctest}
BuildOption(conf): -DDR_LIBS_NO_MP3:BOOL=ON
BuildOption(conf): -DDR_LIBS_NO_WAV:BOOL=ON

BuildRequires:  gcc-c++

%if %{with ctest}
# The build system needs to find all test dependencies, even those that might
# not be used for testing this particular library.
BuildRequires:  cmake(ogg)
BuildRequires:  cmake(flac)
BuildRequires:  pkgconfig(sndfile)
BuildRequires:  pkgconfig(libmpg123)
# For generating some sample flac files
BuildRequires:  sox
%endif

# Header-only library
%global debug_package %{nil}

%global common_description %{expand:
%{summary}.}

%description %{common_description}


%package -n dr_flac-devel
Summary:        %{summary}

BuildArch:      noarch

# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_packaging_header_only_libraries
Provides:       dr_flac-static = %{epoch}:%{version}-%{release}

%description -n dr_flac-devel %{common_description}


%install
# There are no install targets in CMakeLists.txt, so %%cmake_install would do
# nothing. We install manually instead:
install -D --preserve-timestamps --mode=0644 \
    --target='%{buildroot}%{_includedir}' dr_flac.h


%check
%if %{with ctest}
# Don’t bother with %%ctest; it would not run anything.

# Generate a few sample flac files. Based on suggestions by Nikita Sizikov for
# dr_wav in https://bugzilla.redhat.com/show_bug.cgi?id=2571927#c1. Put them in
# “database” layout, in the same default location where the contents of
# https://github.com/mackron/audiovectors would normally go. We can’t use that
# repository in its entirety because it is unpleasantly large and not all of
# the files are under clear and acceptable licenses. If we were feeling very
# thorough, we could possibly use tools/generate.sh from that repository (under
# a public-domain dedication) with ffmpeg to generate a few more test files,
# but this seems unnecessary.
gen() { 
  sox --null --rate 44100 --channels 2 "$@" synth 1 sine 440
}
mkdir --parents external/audiovectors/vectors/flac
pushd external/audiovectors/vectors/flac
gen --bits 8 s8.flac
gen --bits 16 s16.flac
gen --bits 24 s24.flac
gen --bits 32 s32.flac
popd

%{_vpath_builddir}/dr_libs_test
%endif


%files -n dr_flac-devel
%license LICENSE
%doc README.md
%{_includedir}/dr_flac.h


%changelog
%autochangelog
