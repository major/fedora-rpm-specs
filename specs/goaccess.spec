%bcond openssl 1
%bcond zlib 1

Name:           goaccess
Version:        1.13.1
Release:        %autorelease
Summary:        Real-time web log analyzer and interactive viewer
# MIT: GoAccess, khash, Bootstrap CSS (including Normalize.css),
# the UTF-8 decoder and SipHash (using upstream's MIT option).
# BSD-1-Clause: src/tpl.{c,h}
# BSD-3-Clause: resources/js/topojson.v3.min.js
# Apache-2.0: resources/js/hogan.min.js
# ISC: D3 in resources/js/d3.v7.min.js
# Unlicense: pdjson and robust-predicates (embedded in D3).
# LicenseRef-Fedora-Public-Domain: bundled SHA code and Natural Earth map data.
License:        MIT AND BSD-1-Clause AND BSD-3-Clause AND Apache-2.0 AND ISC AND LicenseRef-Fedora-Public-Domain AND Unlicense
URL:            https://goaccess.io/
Source0:        https://tar.goaccess.io/%{name}-%{version}.tar.gz
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gcc
BuildRequires:  libmaxminddb-devel
BuildRequires:  ncurses-devel
BuildRequires:  gettext-devel
%if %{with openssl}
BuildRequires:  openssl-devel
%endif
%if %{with zlib}
BuildRequires:  zlib-ng-compat-devel
%endif
BuildRequires:  make

%description
GoAccess is a real-time web log analyzer and interactive viewer that runs in a
terminal in *nix systems. It provides fast and valuable HTTP statistics for
system administrators that require a visual server report on the fly.

Features:
GoAccess parses the specified web log file and outputs the data to terminal.

* General statistics, bandwidth, etc.
* Time taken to serve the request (useful to track pages that are slowing down
your site).
* Metrics for cumulative, average and slowest running requests.
* Top visitors.
* Requested files & static files.
* 404 or Not Found.
* Hosts, Reverse DNS, IP Location.
* Operating Systems.
* Browsers and Spiders.
* Referring Sites & URLs.
* Keyphrases.
* Geo Location - Continent/Country/City.
* Visitors Time Distribution.
* HTTP Status Codes.
* Ability to output JSON and CSV.
* Tailor GoAccess to suit your own color taste/schemes.
* Support for large datasets + data persistence.
* Support for IPv6.
* Output statistics to HTML. 
and more...

GoAccess allows any custom log format string. Predefined options include, but
not limited to:

* Amazon CloudFront (Download Distribution).
* AWS Elastic Load Balancing.
* Apache/Nginx Common/Combined + VHosts.
* Google Cloud Storage.
* W3C format (IIS).

%prep
%autosetup

%build
autoreconf -fiv
# %%configure --enable-debug --enable-geoip --enable-utf8 --enable-tcb=btree --with-getline
%configure \
    --enable-debug \
    --enable-geoip=mmdb \
    --enable-utf8 \
    --with-getline \
    %{?with_openssl:--with-openssl} \
    %{?with_zlib:--with-zlib}
%make_build

%install
%make_install
%find_lang %{name}

%check
%{buildroot}%{_bindir}/%{name} --version

%files -f %{name}.lang
%license COPYING
%dir %{_sysconfdir}/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/%{name}.conf
%config(noreplace) %{_sysconfdir}/%{name}/browsers.list
%config(noreplace) %{_sysconfdir}/%{name}/podcast.list
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*

%changelog
%autochangelog
