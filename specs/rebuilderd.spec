%bcond check 1

Name:           rebuilderd
Version:        0.29.0
Release:        %autorelease
Summary:        Independent build verification daemon

SourceLicense:  GPL-3.0-or-later
# Rust crates compiled into the executable contribute additional license terms.
# To obtain the following list of licenses, build the package and note the
# output of %%{cargo_license_summary}. This should automatically include the
# licenses of the crates that were bundled as additional Sources.
#
# (Apache-2.0 OR MIT) AND BSD-3-Clause
# (MIT OR Apache-2.0) AND Unicode-DFS-2016
# 0BSD OR MIT OR Apache-2.0
# Apache-2.0
# Apache-2.0 AND ISC AND (MIT OR Apache-2.0)
# Apache-2.0 OR BSL-1.0
# Apache-2.0 OR ISC OR MIT
# Apache-2.0 OR MIT
# Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT
# BSD-2-Clause OR Apache-2.0 OR MIT
# BSD-3-Clause
# GPL-3.0-or-later
# ISC
# MIT
# MIT OR Apache-2.0
# MIT OR Zlib OR Apache-2.0
# MPL-2.0
# Unicode-3.0
# Unlicense OR MIT
# Zlib
# bzip2-1.0.6
License:        %{shrink:
     ((Apache-2.0 OR MIT) AND BSD-3-Clause) AND
     ((MIT OR Apache-2.0) AND Unicode-DFS-2016) AND
     (0BSD OR MIT OR Apache-2.0) AND
     Apache-2.0 AND
     (Apache-2.0 AND ISC AND (MIT OR Apache-2.0)) AND
     (Apache-2.0 OR BSL-1.0) AND
     (Apache-2.0 OR ISC OR MIT) AND
     (Apache-2.0 OR MIT) AND
     (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND
     (BSD-2-Clause OR Apache-2.0 OR MIT) AND
     BSD-3-Clause AND
     GPL-3.0-or-later AND
     ISC AND
     MIT AND
     (MIT OR Apache-2.0) AND
     (MIT OR Zlib OR Apache-2.0) AND
     MPL-2.0 AND
     Unicode-3.0 AND
     (Unlicense OR MIT) AND
     Zlib AND
     bzip2-1.0.6
}

URL:            https://github.com/kpcyrd/rebuilderd
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        %{name}.sysusers
Source2:        %{name}.tmpfiles
Source3:        %{name}-worker.sysusers
Source4:        %{name}-worker.tmpfiles
Source5:        %{name}-worker@.service
# Manually created patch for downstream crate metadata changes
# * Allow rstest through 0.29: https://github.com/kpcyrd/rebuilderd/pull/298
Patch0:         rebuilderd-fix-metadata.diff
# https://github.com/kpcyrd/rebuilderd/pull/292
Patch1:         0001-Filter-other-architectures-on-Fedora.patch

Requires:       shared-mime-info
BuildRequires:  shared-mime-info
BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  systemd-rpm-macros
BuildRequires:  scdoc
BuildRequires:  make
Recommends:     rebuilderd-tools


%description
Independent build verification daemon.

Rebuilderd monitors and reproduces binary packages from source.

%package worker
Summary: Independent build verification worker
Recommends: fedora-repro-build
Requires: group(mock)

%description worker
This package contains the rebuilderd-worker service.

The worker connects to rebuilderd for a new build task, automatically rebuilds
and publishes the results to rebuilderd.

%package tools
Summary: Independent build verification tools

%description tools
This package contains rebuildctl, a CLI tool which queries rebuilderd and can
show the worker, queue and package status.

%prep
%autosetup -n rebuilderd-%{version} -p1
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
make docs

%install
mkdir -p %{buildroot}/%{_bindir}
cp target/rpm/rebuilderd-worker %{buildroot}/%{_bindir}
cp target/rpm/rebuilderd %{buildroot}/%{_bindir}
cp target/rpm/rebuildctl %{buildroot}/%{_bindir}

# worker rebuild helper scripts
install -Dm 755 -t %{buildroot}/%{_libexecdir}/rebuilderd worker/rebuilder-fedora.sh

# systemd units
install -p -D -m 0644 contrib/systemd/rebuilderd.service %{buildroot}/%{_unitdir}/rebuilderd.service
install -p -D -m 0644 contrib/systemd/rebuilderd-sync@.service %{buildroot}/%{_unitdir}/rebuilderd-sync@.service
install -p -D -m 0644 contrib/systemd/rebuilderd-sync@.timer %{buildroot}/%{_unitdir}/rebuilderd-sync@.timer
install -p -D -m 0644 %{SOURCE5} %{buildroot}/%{_unitdir}/%{name}-worker@.service

# sysusers / tmpfiles
install -p -D -m 0644 %{SOURCE1} %{buildroot}%{_sysusersdir}/%{name}.conf
install -p -D -m 0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/%{name}.conf
install -p -D -m 0644 %{SOURCE3} %{buildroot}%{_sysusersdir}/%{name}-worker.conf
install -p -D -m 0644 %{SOURCE4} %{buildroot}%{_tmpfilesdir}/%{name}-worker.conf

install -d -m 0755 %{buildroot}/var/lib/%{name}/
install -d -m 0755 %{buildroot}/var/lib/%{name}-worker/

# config files
install -p -D -m 0600 contrib/confs/rebuilderd-worker.conf %{buildroot}%{_sysconfdir}/rebuilderd-worker.conf
install -p -D -m 0600 contrib/confs/%{name}.conf %{buildroot}%{_sysconfdir}/rebuilderd.conf
install -p -D -m 0600 contrib/confs/%{name}-sync.conf %{buildroot}%{_sysconfdir}/rebuilderd-sync.conf

# man pages
install -p -D -m 0644 contrib/docs/rebuilderd.1 %{buildroot}%{_mandir}/man1/rebuilderd.1
install -p -D -m 0644 contrib/docs/rebuilderd-worker.1 %{buildroot}%{_mandir}/man1/rebuilderd-worker.1
install -p -D -m 0644 contrib/docs/rebuildctl.1 %{buildroot}%{_mandir}/man1/rebuildctl.1
install -p -D -m 0644 contrib/docs/rebuilderd.conf.5 %{buildroot}%{_mandir}/man5/rebuilderd.conf.5
install -p -D -m 0644 contrib/docs/rebuilderd-sync.conf.5 %{buildroot}%{_mandir}/man5/rebuilderd-sync.conf.5
install -p -D -m 0644 contrib/docs/rebuilderd-worker.conf.5 %{buildroot}%{_mandir}/man5/rebuilderd-worker.conf.5

# generate and install shell completions
target/rpm/rebuildctl completions bash > rebuildctl.bash
target/rpm/rebuildctl completions fish > rebuildctl.fish
target/rpm/rebuildctl completions zsh > _rebuildctl
 
install -Dpm 0644 rebuildctl.bash -t %{buildroot}/%{bash_completions_dir}
install -Dpm 0644 rebuildctl.fish -t %{buildroot}/%{fish_completions_dir}
install -Dpm 0644 _rebuildctl -t %{buildroot}/%{zsh_completions_dir}

%if %{with check}
%check
# limit parallelism to avoid hitting resource limits (open files)
export RUST_TEST_THREADS=1
%cargo_test
%endif

%post
%systemd_post rebuilderd.service rebuilderd-sync@.service rebuilderd-sync@.timer

%post worker
%systemd_post rebuilderd-worker@.service

%preun
%systemd_preun rebuilderd.service rebuilderd-sync@.service rebuilderd-sync@.timer

%preun worker
%systemd_preun rebuilderd-worker@.service

%postun
%systemd_postun_with_restart rebuilderd.service
%systemd_postun rebuilderd-sync@.service rebuilderd-sync@.timer

%postun worker
%systemd_postun rebuilderd-worker@.service

%files
%license LICENSE
%license LICENSE.dependencies
%doc README.md

%{_bindir}/rebuilderd

%{_sysusersdir}/%{name}.conf
%{_tmpfilesdir}/%{name}.conf

%dir %attr(0770,rebuilderd,rebuilderd) /var/lib/rebuilderd

%config(noreplace) %attr(0640,rebuilderd,rebuilderd) %{_sysconfdir}/rebuilderd.conf
%config(noreplace) %attr(0640,rebuilderd,rebuilderd) %{_sysconfdir}/rebuilderd-sync.conf

%{_mandir}/man1/rebuilderd.1*
%{_mandir}/man5/rebuilderd.conf.5*
%{_mandir}/man5/rebuilderd-sync.conf.5*

%{_unitdir}/rebuilderd.service
%{_unitdir}/rebuilderd-sync@.service
%{_unitdir}/rebuilderd-sync@.timer

%files worker
%license LICENSE
%license LICENSE.dependencies

%{_bindir}/rebuilderd-worker

%config(noreplace) %attr(0640,rebuilderd-worker,rebuilderd-worker) %{_sysconfdir}/rebuilderd-worker.conf

%{_mandir}/man1/rebuilderd-worker.1*
%{_mandir}/man5/rebuilderd-worker.conf.5*

%{_libexecdir}/rebuilderd/rebuilder-fedora.sh

%{_sysusersdir}/%{name}-worker.conf
%{_tmpfilesdir}/%{name}-worker.conf
%{_unitdir}/rebuilderd-worker@.service

%dir %attr(0770,rebuilderd-worker,rebuilderd-worker) /var/lib/rebuilderd-worker

%files tools
%license LICENSE
%license LICENSE.dependencies

%{_bindir}/rebuildctl

%{bash_completions_dir}/rebuildctl.bash
%{fish_completions_dir}/rebuildctl.fish
%{zsh_completions_dir}/_rebuildctl

%{_mandir}/man1/rebuildctl.1*

%changelog
%autochangelog
