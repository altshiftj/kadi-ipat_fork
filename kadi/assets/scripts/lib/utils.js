import moment from 'moment';

const utils = {
  filesizeFormat: function(bytes, binary=false) {
    const base = binary ? 1024 : 1000;
    const prefixes = [
      binary ? 'KiB' : 'kB',
      binary ? 'MiB' : 'MB',
      binary ? 'GiB' : 'GB',
      binary ? 'TiB' : 'TB',
      binary ? 'PiB' : 'PB'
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
  },

  capitalize: function(string) {
    if (string.length === 0) {
      return string;
    }
    return string.charAt(0).toUpperCase() + string.slice(1);
  },

  pluralize: function(string, number, singular='', plural='s') {
    if (number === 1) {
      return string + singular;
    }
    return string + plural;
  },

  truncate: function(string, length) {
    const originalLength = string.length;
    string = string.substring(0, length);

    if (originalLength > length) {
      string += '...';
    }
    return string;
  },

  removeFromList: function(list, item) {
    let index = list.indexOf(item);
    while (index >= 0) {
      list.splice(index, 1);
      index = list.indexOf(item);
    }
  },

  paginateList: function(list, page, perPage) {
    const start = (page - 1) * perPage;
    const end = start + perPage;
    return list.slice(start, end);
  },

  confirm: function(text, callback, ...args) {
    if (confirm(text)) {
      callback(...args);
    }
  },

  insertString: function(string, index, toInsert) {
    if (index > 0) {
      return `${string.slice(0, index)}${toInsert}${string.slice(index)}`;
    }
    return toInsert + string;
  },

  getProp: function(object, property) {
    const props = property.split('.');
    let result = object;

    for (let prop of props) {
      result = result[prop];
    }
    return result;
  },

  asList: function(list) {
    if (!Array.isArray(list)) {
      list = [list];
    }
    return list;
  },

  timestamp: function(datestring) {
    return moment(Date.parse(datestring)).format('YYYYMMDDHHmmss');
  }
};

export default utils;
