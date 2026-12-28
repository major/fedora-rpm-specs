# The RPM macro cargo_target can be defined to specify the Rust target to use
# during the build.  When undefined, the distro's default target is used.

# Disable tests by default since VMs can't run in containerized Fedora builds.
%bcond check    0

# The cpu-template-helper program only supports aarch64 and x86_64 CPUs.
%bcond cth      %{lua:print(("ax"):find(rpm.expand("%{_target_cpu}"):sub(1,1)) or 0)}

# The jailer's documentation says only musl targets are supported.
%bcond jailer   %{lua:print(rpm.expand("%{?cargo_target}"):find("musl") or 0)}

Name:           firecracker
Version:        1.19.0
Release:        1%{?dist}

Summary:        Secure and fast microVMs for serverless computing
SourceLicense:  Apache-2.0 AND (Apache-2.0 OR MIT)
License:        Apache-2.0 AND BSD-3-Clause AND ISC AND MIT AND Unicode-3.0 AND Unicode-DFS-2016 AND (0BSD OR Apache-2.0 OR MIT) AND (Apache-2.0 OR BSD-2-Clause OR MIT) AND (Apache-2.0 OR ISC OR MIT-0) AND (Apache-2.0 OR MIT OR Zlib) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND (MIT OR Unlicense)
URL:            https://firecracker-microvm.github.io/

Source0:        https://github.com/firecracker-microvm/firecracker/archive/v%{version}/%{name}-%{version}.tar.gz

# Bundle forked versions of existing crates to avoid conflicts with upstreams.
Source1:        https://github.com/firecracker-microvm/micro-http/archive/0fa811772ef02d99604c580b8ef4c21072792759/micro_http-0fa8117.tar.gz
Provides:       bundled(crate(micro_http)) = 0.1.0^git0fa8117

# Bundle crates that shouldn't be packaged/encouraged due to unsound code.
Source2:        https://crates.io/api/v1/crates/bitcode/0.6.9/download#/bitcode-0.6.9.crate
Provides:       bundled(crate(bitcode)) = 0.6.9
Source3:        bitcode-0.6.9-dependencies.patch

# Edit crate dependencies to track what is packaged in Fedora.
Patch:          %{name}-1.19.0-remove-criterion.patch
Patch:          %{name}-1.19.0-remove-device_tree.patch

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  libseccomp-devel
%if %{defined cargo_target}
BuildRequires:  rust-std-static-%{cargo_target}
%endif

ExclusiveArch:  aarch64 x86_64

%description
Firecracker is an open source virtualization technology that is purpose-built
for creating and managing secure, multi-tenant container and function-based
services that provide serverless operational models.  Firecracker runs
workloads in lightweight virtual machines, called microVMs, which combine the
security and isolation properties provided by hardware virtualization
technology with the speed and flexibility of containers.
%{!?with_jailer:
This package does not include all of the security features of an official
release.  It is not production ready without additional sandboxing.}


%prep
%autosetup -p1
mkdir forks
tar --transform='s,^[^/]*,micro_http,' -C forks -xzf %{SOURCE1}
tar --transform='s,^[^/]*,bitcode,' -C forks -xzf %{SOURCE2}
sed -i -e 's,^\(bitcode\|micro_http\) = .*,\1 = { path = "../../forks/\1" },' src/*/Cargo.toml
patch -p1 -d forks/bitcode < %{SOURCE3}
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build -- --package={%{?with_cth:cpu-template-helper,}firecracker,%{?with_jailer:jailer,}rebase-snap,seccompiler,snapshot-editor} %{?cargo_target:--target=%{cargo_target}}
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies

%install
install -pm 0755 -Dt %{buildroot}%{_bindir} target/%{?cargo_target}/rpm/{%{?with_cth:cpu-template-helper,}firecracker,%{?with_jailer:jailer,}rebase-snap,seccompiler-bin,snapshot-editor}

# Ship the built-in seccomp JSON as an example that can be edited and compiled.
ln -fn resources/seccomp/%{cargo_target}.json seccomp-filter.json ||
ln -fn resources/seccomp/unimplemented.json seccomp-filter.json

# Prune unused images from the documentation directory prior to installation.
for image in docs/images/*
do grep --exclude-dir=images -FIqre "${image##*/}" docs *.md || rm -f "$image"
done

%if %{with check}
%check
%cargo_test -- %{!?with_cth:--exclude=cpu-template-helper} %{!?with_jailer:--exclude=jailer} %{?cargo_target:--target=%{cargo_target}} --workspace
%endif


%files
%{?with_cth:%{_bindir}/cpu-template-helper}
%{_bindir}/firecracker
%{?with_jailer:%{_bindir}/jailer}
%{_bindir}/rebase-snap
%{_bindir}/seccompiler-bin
%{_bindir}/snapshot-editor
%doc seccomp-filter.json
%doc src/firecracker/swagger/firecracker.yaml
%doc docs CHANGELOG.md CHARTER.md CODE_OF_CONDUCT.md CONTRIBUTING.md CREDITS.md FAQ.md MAINTAINERS.md README.md SECURITY.md SPECIFICATION.md
%license LICENSE LICENSE.dependencies NOTICE THIRD-PARTY


%changelog
* Wed Dec 16 2026 David Michael <fedora.dm0@gmail.com> - 1.19.0-1
- Update to the 1.19.0 release.

* Wed Jul 15 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.13.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_45_Mass_Rebuild

* Fri Jan 16 2026 Fedora Release Engineering <releng@fedoraproject.org> - 1.13.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Tue Sep 02 2025 David Michael <fedora.dm0@gmail.com> - 1.13.1-1
- Update to the 1.13.1 release.

* Wed Jul 23 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.12.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Jun 24 2025 David Michael <fedora.dm0@gmail.com> - 1.12.1-1
- Update to the 1.12.1 release.

* Wed May 07 2025 David Michael <fedora.dm0@gmail.com> - 1.12.0-1
- Update to the 1.12.0 release.

* Sun Mar 30 2025 David Michael <fedora.dm0@gmail.com> - 1.11.0-1
- Update to the 1.11.0 release.

* Thu Jan 16 2025 Fedora Release Engineering <releng@fedoraproject.org> - 1.10.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Wed Nov 13 2024 David Michael <fedora.dm0@gmail.com> - 1.10.1-1
- Update to the 1.10.1 release.

* Thu Nov 07 2024 David Michael <fedora.dm0@gmail.com> - 1.10.0-1
- Update to the 1.10.0 release.

* Thu Oct 03 2024 David Michael <fedora.dm0@gmail.com> - 1.9.1-1
- Update to the 1.9.1 release.

* Mon Sep 02 2024 David Michael <fedora.dm0@gmail.com> - 1.9.0-1
- Update to the 1.9.0 release.

* Wed Jul 17 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.8.0-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Tue Jul 09 2024 David Michael <fedora.dm0@gmail.com> - 1.8.0-1
- Update to the 1.8.0 release.

* Thu Apr 25 2024 David Michael <fedora.dm0@gmail.com> - 1.7.0-2
- Sync vm-superio with the upstream version fixing the vmm-sys-util CVE.

* Mon Mar 18 2024 David Michael <fedora.dm0@gmail.com> - 1.7.0-1
- Update to the 1.7.0 release.

* Sun Jan 28 2024 David Michael <fedora.dm0@gmail.com> - 1.6.0-6
- Sync linux-loader with the upstream version fixing the vmm-sys-util CVE.

* Wed Jan 24 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.6.0-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Fri Jan 19 2024 David Michael <fedora.dm0@gmail.com> - 1.6.0-4
- Backport the userfaultfd update for its unrecognized ioctl fixes.

* Fri Jan 19 2024 Fedora Release Engineering <releng@fedoraproject.org> - 1.6.0-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Thu Jan 11 2024 David Michael <fedora.dm0@gmail.com> - 1.6.0-2
- Backport changes to update vmm-sys-util for CVE-2023-50711.

* Wed Dec 20 2023 David Michael <fedora.dm0@gmail.com> - 1.6.0-1
- Update to the 1.6.0 release.

* Tue Dec 05 2023 David Michael <fedora.dm0@gmail.com> - 1.5.1-1
- Update to the 1.5.1 release.

* Thu Oct 12 2023 David Michael <fedora.dm0@gmail.com> - 1.5.0-1
- Update to the 1.5.0 release.

* Sun Oct 01 2023 Fabio Valentini <decathorpe@gmail.com> - 1.4.1-3
- Rebuild for aes-gcm v0.10.3 / CVE-2023-42811.

* Tue Sep 19 2023 Fabio Valentini <decathorpe@gmail.com> - 1.4.1-2
- Rebuild for vm-memory v0.12.2 / CVE-2023-41051.

* Wed Aug 09 2023 David Michael <fedora.dm0@gmail.com> - 1.4.1-1
- Update to the 1.4.1 release.

* Mon Jul 24 2023 David Michael <fedora.dm0@gmail.com> - 1.4.0-2
- Backport updates for the kvm-ioctls, linux-loader, and vm-memory crates.
- Port arm64 to the new kvm-ioctls CPU register API.

* Wed Jul 19 2023 David Michael <fedora.dm0@gmail.com> - 1.4.0-1
- Update to the 1.4.0 release.

* Wed May 24 2023 David Michael <fedora.dm0@gmail.com> - 1.3.3-1
- Update to the 1.3.3 release.

* Thu Apr 27 2023 David Michael <fedora.dm0@gmail.com> - 1.3.2-1
- Update to the 1.3.2 release.

* Mon Mar 06 2023 David Michael <fedora.dm0@gmail.com> - 1.3.1-1
- Update to the 1.3.1 release.

* Thu Mar 02 2023 David Michael <fedora.dm0@gmail.com> - 1.3.0-1
- Initial package.
