%global ghostty_minisign_key RWQlAjJC23149WL2sEpT/l0QKy7hMIFhYdQOFy0Z7z7PbneUgvlsnYcV

Name:           libghostty-vt
Version:        1.0.2
Release:        2%{?dist}
Summary:        Portable, high-performance C library for terminal emulation

License:        MIT AND (Apache-2.0 OR BSD-3-Clause) AND (Apache-2.0 OR MIT) AND (MIT AND Unicode-3.0)
URL:            https://lib.ghostty.org/vt/
Source0:        https://release.files.ghostty.org/%{name}/%{version}/%{name}-%{version}.tar.gz
Source1:        https://release.files.ghostty.org/%{name}/%{version}/%{name}-%{version}-deps.tar.gz
Source2:        https://release.files.ghostty.org/%{name}/%{version}/%{name}-%{version}.tar.gz.minisig
Source3:        https://release.files.ghostty.org/%{name}/%{version}/%{name}-%{version}-deps.tar.gz.minisig

# Backports from upstream (0 ~ 499)

# Proposed upstream (500 ~ 999)

# Downstream only patches (1000+)
## Conditionalize the static link library target on static lib existence
Patch1000:      %{name}-cmake-conditionalize-static-lib.diff

ExclusiveArch:  %{zig_arches}

BuildRequires:  cmake
BuildRequires:  minisign
BuildRequires:  (zig >= 0.17 with zig < 0.18)
BuildRequires:  zig-rpm-macros

# Bundled code at runtime per libghostty-vt-third-party.json
# NOTE: This needs to be evaluated every update with the libghostty-vt-third-party.json file!
## Apache-2.0 OR BSD-3-Clause
Provides:       bundled(highway) = 1.2.0
## Apache-2.0 OR MIT
Provides:       bundled(simdutf) = 9.0.0
## MIT
Provides:       bundled(translate_c) = 2.0.0
## MIT AND Unicode-3.0
Provides:       bundled(uucode) = 0.2.0
## Apache-2.0 OR MIT
Provides:       bundled(wuffs) = 0.4.0~alpha.10

%description
libghostty-vt is a portable, high-performance C library for terminal emulation.

It is highly generic: you give it the bytes a program writes, and it processes
and exposes the state of the terminal such as the screen, the cursor,
the scrollback, etc.

It is high-performance: the IO throughput is best-in-class and faster than any
other known terminal emulator. Memory usage is highly optimized, one
libghostty-vt consumer was able to run 10,000 active (input/output)
terminals with a running shell on a 4 core 8 GB Linux machine.


%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.


%prep
# Verify signatures of sources with minisign before doing anything
minisign -V -P %{ghostty_minisign_key} -m %{S:0} -x %{S:2}
minisign -V -P %{ghostty_minisign_key} -m %{S:1} -x %{S:3}

%autosetup -p1
%zig_prep

# Extract deps into zig package dir
tar -xf %{S:1} -C %{_zig_package_dir} --strip-components=1

# NOTE: This needs to be evaluated every update with the libghostty-vt-third-party.json file!
# Capture licenses of third party deps
mkdir -p deps/third-party-licenses/{highway,simdutf,translate_c,uucode,wuffs}
## highway
cp %{_zig_package_dir}/N-V-__8AAGmZhABbsPJLfbqrh6JTHsXhY6qCaLAQyx25e0XE/LICENSE* deps/third-party-licenses/highway
## simdutf
cp pkg/simdutf/vendor/LICENSE* deps/third-party-licenses/simdutf
## wuffs
cp %{_zig_package_dir}/N-V-__8AAP5JWgCGP_AD0teWpa4krRvE9VPZzvviGdbmN4jI/LICENSE* deps/third-party-licenses/wuffs
## translate_c
cp %{_zig_package_dir}/translate_c-*/LICENSE* deps/third-party-licenses/translate_c
## uucode
cp %{_zig_package_dir}/uucode-*/LICENSE* deps/third-party-licenses/uucode



%build
%zig_build


%install
%zig_install

# Don't package static link library data
rm %{buildroot}%{_libdir}/%{name}.a
rm %{buildroot}%{_libdir}/pkgconfig/%{name}-static.pc


%files
%license LICENSE
%license deps/%{name}-third-party.json deps/third-party-licenses
%{_libdir}/%{name}.so.1{,.*}


%files devel
%{_includedir}/ghostty/
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/%{name}.pc
%{_libdir}/cmake/ghostty-vt/


%changelog
* Wed Dec 09 2026 Neal Gompa <ngompa@fedoraproject.org> - 1.0.2-2
- Add cmake build dependency for generated cmake Provides

* Wed Dec 09 2026 Neal Gompa <ngompa@fedoraproject.org> - 1.0.2-1
- Initial package (rhbz#2595386)
