%global commit      04e02231401d14808b487cb7f2e35b7a488fdea5
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global commitdate  20261208
%global pkg         frimacs

Name:           emacs-%{pkg}
# frimacs.el says Version: 1.0; upstream has no tags. The data files of
# this commit describe the FriCAS 1.4.0 library.
Version:        1.0^%{commitdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Emacs modes for the FriCAS computer algebra system

License:        MIT
URL:            https://github.com/pdo/%{pkg}
Source0:        %{url}/archive/%{commit}/%{pkg}-%{shortcommit}.tar.gz

BuildArch:      noarch
BuildRequires:  emacs-nw

Requires:       emacs(bin)%{?_emacs_version: >= %{_emacs_version}}
# frimacs-run-fricas starts "fricas -noht"; editing .input and .spad files
# works without it.
Recommends:     fricas

%description
Frimacs makes it easier to work with and understand the FriCAS computer
algebra system. It has major modes for an interactive FriCAS session, for
FriCAS help, for FriCAS input (.input) files and for SPAD (.spad) and Boot
(.boot) library sources, with highlighting of package, domain and category
names and pop-up summaries of their operations. It also has ob-fricas, a
FriCAS back end for Org-Babel.

Start a session with M-x frimacs-run-fricas.


%prep
%autosetup -n %{pkg}-%{commit} -p1


%build
# frimacs-build-utils.el only builds and uploads upstream's ELPA tarballs.
# frimacs-extras.el only loads frimacs eagerly and defines run-fricas;
# org-babel finds ob-fricas on load-path by itself.
rm frimacs-build-utils.el extras/frimacs-extras.el
mv extras/ob-fricas.el .
%{_emacs_bytecompile} *.el
emacs -batch -Q --eval '(loaddefs-generate "." (expand-file-name "%{pkg}-autoloads.el"))'
test -s %{pkg}-autoloads.el

cat > %{pkg}-init.el <<'EOF'
(add-to-list 'load-path "%{_emacs_sitelispdir}/%{pkg}")
(load "%{pkg}-autoloads" nil t)
EOF


%install
install -d %{buildroot}%{_emacs_sitelispdir}/%{pkg}/data
install -pm 0644 *.el *.elc %{buildroot}%{_emacs_sitelispdir}/%{pkg}/
install -pm 0644 data/*.dat %{buildroot}%{_emacs_sitelispdir}/%{pkg}/data/
rm %{buildroot}%{_emacs_sitelispdir}/%{pkg}/%{pkg}-init.el
install -Dpm 0644 %{pkg}-init.el %{buildroot}%{_emacs_sitestartdir}/%{pkg}-init.el


%check
# The installed tree as Emacs sees it at startup: the site-start file, the
# autoloads, the anchored auto-mode-alist entries, and the data files
# read from the installed data directory.
emacs -batch -Q \
    --eval '(setq load-path (cons "%{buildroot}%{_emacs_sitelispdir}/%{pkg}" load-path))' \
    --eval '(load "%{pkg}-autoloads" nil t)' \
    --eval '(progn
  (dolist (c (quote (("a.input" . frimacs-input-mode)
                     ("a.spad" . frimacs-spad-mode)
                     ("a.boot" . frimacs-boot-mode)
                     ("/home/u/.inputrc" . nil))))
    (let ((m (assoc-default (car c) auto-mode-alist (quote string-match))))
      (unless (if (cdr c) (eq m (cdr c))
                (not (string-prefix-p "frimacs-" (format "%%s" m))))
        (error "%%s -> %%s, expected %%s" (car c) m (cdr c)))))
  (with-temp-buffer (frimacs-input-mode))
  (unless (string-prefix-p "%{buildroot}" frimacs-data-dir)
    (error "data dir %%s" frimacs-data-dir))
  (unless (member "Integer" frimacs-standard-domain-names)
    (error "no Integer in the domain data"))
  (require (quote ob-fricas)))'


%files
%license LICENCE
%doc README.md
%{_emacs_sitelispdir}/%{pkg}/
%{_emacs_sitestartdir}/%{pkg}-init.el


%changelog
* Tue Dec 22 2026 Ilia Gradina <ilgrad@fedoraproject.org> - 1.0^20261208git04e0223-1
- Initial package
