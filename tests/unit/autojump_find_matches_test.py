#!/usr/bin/env python
# -*- coding: utf-8 -*-
import importlib.machinery
import importlib.util
import os
import sys

import pytest

sys.path.append(os.path.join(os.getcwd(), 'bin'))  # noqa
from autojump_data import Entry

_loader = importlib.machinery.SourceFileLoader(
    'autojump_script', os.path.join(os.getcwd(), 'bin', 'autojump'),
)
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
autojump = importlib.util.module_from_spec(_spec)
_loader.exec_module(autojump)


@pytest.fixture
def entries():
    return [
        Entry('/datastore/private/cosmx', 10),
        Entry('/datastore/some/where/else/cosmx', 20),
        Entry('/home/user/cosmx', 5),
    ]


def _no_fs(*args, **kwargs):
    raise AssertionError('filesystem accessed during tab completion')


def test_tab_completion_does_not_touch_filesystem(monkeypatch, entries):
    monkeypatch.setattr(os.path, 'realpath', _no_fs)
    monkeypatch.setattr(os.path, 'exists', _no_fs)
    monkeypatch.setattr(os, 'stat', _no_fs)
    monkeypatch.setattr(os, 'lstat', _no_fs)

    paths = [
        e.path for e in
        autojump.find_matches(entries, ['cosm'], check_entries=False)
    ]
    assert paths[:3] == [
        '/datastore/some/where/else/cosmx',
        '/datastore/private/cosmx',
        '/home/user/cosmx',
    ]


def test_tab_completion_excludes_cwd(monkeypatch, entries):
    monkeypatch.setattr(os, 'getcwdu', lambda: '/real/dir', raising=False)
    monkeypatch.setattr(os, 'getcwd', lambda: '/real/dir')
    monkeypatch.setenv('PWD', '/home/user/cosmx')

    paths = set(
        e.path for e in
        autojump.find_matches(entries, ['cosm'], check_entries=False)
    )
    assert '/home/user/cosmx' not in paths
    assert '/datastore/private/cosmx' in paths
