import jQuery from 'jquery';
import Vue from 'vue';
import 'bootstrap';
import 'bootstrap-datepicker';

import utils from 'scripts/lib/utils';
import 'styles/main.scss';

// Globally accessible objects for templates and dependent libraries.
window.$ = window.jQuery = jQuery;
window.Vue = Vue;
kadi.utils = utils;

// Global Vue settings.
Vue.options.delimiters = ['{$', '$}'];

Vue.prototype.$ = Vue.prototype.jQuery = jQuery;
Vue.prototype.kadi = kadi;

Vue.mixin({
  beforeCreate() {
    const libs = this.$options.libs;
    if (libs) {
       for (let key in libs) {
         this[key] = libs[key];
       }
    }
  }
});

// For now all Vue components are registered globally.
const requireComponent = require.context('./components', true, /\.vue$/);

requireComponent.keys().forEach(fileName => {
  const componentConfig = requireComponent(fileName);
  const componentName = fileName.split('/').pop().replace(/\.\w+$/, '');
  Vue.component(componentName, componentConfig.default);
});

// Global jQuery settings.
$.ajaxSetup({
  contentType: 'application/json',
  accepts: 'application/json',
  headers: {
    'X-CSRF-TOKEN': kadi.js_resources.csrf_token
  }
});

// Global Bootstrap settings.
let whiteList = $.fn.popover.Constructor.Default.whiteList;

whiteList.table = [];
whiteList.thead = [];
whiteList.tbody = [];
whiteList.tr = [];
whiteList.th = [];
whiteList.td = [];
whiteList.button = [];
