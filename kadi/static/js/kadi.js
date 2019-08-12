var kadi = kadi || {};

kadi.js_resources = kadi.js_resources || {};

// jQuery settings
$.ajaxSetup({
  contentType: 'application/json',
  accepts: 'application/json',
  headers: {
    'X-CSRF-TOKEN': kadi.js_resources.csrf_token
  }
});

// Bootstrap settings
let whiteList = $.fn.popover.Constructor.Default.whiteList;

whiteList.table = [];
whiteList.thead = [];
whiteList.tbody = [];
whiteList.tr = [];
whiteList.th = [];
whiteList.td = [];
whiteList.button = [];

// Vue settings
Vue.options.delimiters = ['{$', '$}'];

Vue.prototype.kadi = kadi;
Vue.prototype.$ = $;
Vue.prototype.jQuery = jQuery;
Vue.prototype.moment = moment;

/*!
 * The filesizeFormat function is based on Jinja's filesizeformat filter
 * which is available on the following URL:
 * https://github.com/pallets/jinja/blob/2.10.x/jinja2/filters.py
 *
 * Jinja2 is licensed under the three-clause BSD license as followed:
 * =====================================================================
 * Copyright (c) 2009 by the Jinja Team, see AUTHORS for more details.
 *
 * Some rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are
 * met:
 *
 *     * Redistributions of source code must retain the above copyright
 *       notice, this list of conditions and the following disclaimer.
 *
 *     * Redistributions in binary form must reproduce the above
 *       copyright notice, this list of conditions and the following
 *       disclaimer in the documentation and/or other materials provided
 *       with the distribution.
 *
 *     * The names of the contributors may not be used to endorse or
 *       promote products derived from this software without specific
 *       prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
 * "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
 * LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
 * A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
 * OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
 * SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
 * LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
 * DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
 * THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
 * (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
 * OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 * =====================================================================
 */
kadi.filesizeFormat = function(bytes, binary=false) {
  const base = binary ? 1024 : 1000;
  const prefixes = [
    binary ? 'KiB' : 'kB',
    binary ? 'MiB' : 'MB',
    binary ? 'GiB' : 'GB',
    binary ? 'TiB' : 'TB',
    binary ? 'PiB' : 'PB',
    binary ? 'EiB' : 'EB',
    binary ? 'ZiB' : 'ZB',
    binary ? 'YiB' : 'YB'
  ];

  if (bytes === 1) {
    return '1 Byte';
  } else if (bytes < base) {
    return bytes + ' Bytes';
  } else {
    let unit = 0;
    let num = 0;
    for (let i = 0; i < prefixes.length; i++) {
      unit = Math.pow(base, i + 2);
      if (bytes < unit) {
        num = Number(base * bytes / unit);
        return `${num.toFixed(1)} ${prefixes[i]}`;
      }
    }
    return `${num.toFixed(1)} ${prefixes[prefixes.length - 1]}`;
  }
}

kadi.capitalize = function(string) {
  if (string.length === 0) {
    return string;
  }
  return string.charAt(0).toUpperCase() + string.slice(1);
}

kadi.pluralize = function(string, number, singular='', plural='s') {
  if (number === 1) {
    return string + singular;
  }
  return string + plural;
}

kadi.truncate = function(string, length) {
  const originalLength = string.length;
  string = string.substring(0, length);

  if (originalLength > length) {
    string += '...';
  }
  return string;
}

kadi.removeFromList = function(list, item) {
  let index = list.indexOf(item);
  while (index >= 0) {
    list.splice(index, 1);
    index = list.indexOf(item);
  }
}

kadi.paginateList = function(list, page, perPage) {
  const start = (page - 1) * perPage;
  const end = start + perPage;
  return list.slice(start, end);
}

kadi.confirm = function(text, callback, ...args) {
  if (confirm(text)) {
    callback(...args);
  }
}

kadi.insertString = function(string, index, toInsert) {
  if (index > 0) {
    return `${string.slice(0, index)}${toInsert}${string.slice(index)}`;
  }
  return toInsert + string;
}

kadi.getProp = function(object, property) {
  const props = property.split('.');
  let result = object;

  for (let prop of props) {
    result = result[prop];
  }
  return result;
}

kadi.asList = function(list) {
  if (!Array.isArray(list)) {
    list = [list];
  }
  return list;
}
