%global modsecurity_config_version 3.0.19

Name:           nginx-mod-modsecurity
Version:        1.0.6
Release:        %autorelease
Summary:        ModSecurity v3 nginx connector

License:        Apache-2.0
URL:            https://github.com/owasp-modsecurity/ModSecurity-nginx
Source0:        %{url}/releases/download/v%{version}/ModSecurity-nginx-v%{version}.tar.gz
Source1:        https://raw.githubusercontent.com/owasp-modsecurity/ModSecurity/v%{modsecurity_config_version}/modsecurity.conf-recommended
Source2:        https://raw.githubusercontent.com/owasp-modsecurity/ModSecurity/v%{modsecurity_config_version}/unicode.mapping
Source3:        nginx.conf.modsecurity
Source4:        %{url}/releases/download/v%{version}/ModSecurity-nginx-v%{version}.tar.gz.asc
# Key 0B2BA1924065B44691202A2AD286E022149F0F6E
Source5:        OWASP_ModSecurity.asc

BuildRequires:  gcc
BuildRequires:  libmodsecurity-devel
BuildRequires:  nginx-mod-devel
BuildRequires:  openpgpverify
BuildRequires:  pcre2-devel
Requires:       nginx-filesystem

%description
The ModSecurity-nginx connector is the connection point between nginx and
libmodsecurity (ModSecurity v3). Said another way, this project provides a
communication channel between nginx and libmodsecurity. This connector is
required to use LibModSecurity with nginx.

The ModSecurity-nginx connector takes the form of an nginx module. The module
simply serves as a layer of communication between nginx and ModSecurity

%prep
%{openpgpverify} --keyring='%{SOURCE5}' --signature='%{SOURCE4}' --data='%{SOURCE0}'
%autosetup -n ModSecurity-nginx-v%{version}

# Change the default audit log path to avoid issues with SELinux.
sed 's:/var/log/modsec_audit.log:/var/log/nginx/modsec_audit.log:' '%{SOURCE1}' > modsecurity.conf

%build
%nginx_modconfigure
%nginx_modbuild

%install
pushd %{_vpath_builddir}
install -dm 0755 %{buildroot}%{nginx_moddir}
install -pm 0755 ngx_http_modsecurity_module.so %{buildroot}%{nginx_moddir}
install -dm 0755 %{buildroot}%{nginx_modconfdir}
echo 'load_module "%{nginx_moddir}/ngx_http_modsecurity_module.so";' \
    > %{buildroot}%{nginx_modconfdir}/mod-modsecurity.conf
popd
install -dm 0755 %{buildroot}%{_sysconfdir}/nginx/conf.d/
install -pm 0644 modsecurity.conf %{buildroot}%{_sysconfdir}/nginx/modsecurity.conf
install -pm 0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/nginx/unicode.mapping
install -pm 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/nginx/nginx.conf.modsecurity

%files
%license LICENSE
%doc README.md
%{nginx_moddir}/ngx_http_modsecurity_module.so
%{nginx_modconfdir}/mod-modsecurity.conf
%config(noreplace) %{_sysconfdir}/nginx/modsecurity.conf
%{_sysconfdir}/nginx/nginx.conf.modsecurity
%{_sysconfdir}/nginx/unicode.mapping

%changelog
%autochangelog
