Name:           mcp-koji
Version:        1.1.1
Release:        %autorelease
Summary:        MCP server for the Koji build system
License:        Apache-2.0
URL:            https://github.com/lemenkov/mcp-koji
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): -l mcp_koji
# Also make it installable as python3-mcp-koji
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that exposes a Koji build system as
read-only MCP tools (query builds, tasks, tags, task logs and user info). The
target hub is configurable, so the same server works with Fedora Koji, CentOS
CBS, RPM Fusion or any other Koji instance. It is a read-only client of the
Koji XML-RPC API.

It is packaged as a systemd template, one instance per hub: enable
mcp-koji@fedora or mcp-koji@cbs, each configured from /etc/sysconfig/mcp-koji-*.

%install -a
install -Dpm0644 mcp-koji@.service %{buildroot}%{_unitdir}/mcp-koji@.service
install -Dpm0644 mcp-koji-fedora %{buildroot}%{_sysconfdir}/sysconfig/mcp-koji-fedora
install -Dpm0644 mcp-koji-cbs %{buildroot}%{_sysconfdir}/sysconfig/mcp-koji-cbs

%post
%systemd_post mcp-koji@.service

%preun
%systemd_preun mcp-koji@\*.service

%postun
%systemd_postun_with_restart mcp-koji@\*.service

%files -f %{pyproject_files}
%doc README.md
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-koji-fedora
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-koji-cbs
%{_bindir}/mcp-koji
%{_unitdir}/mcp-koji@.service

%changelog
%autochangelog
