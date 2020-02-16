/* Copyright 2020 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

import jQuery from 'jquery';
import Vue from 'vue';
import 'bootstrap';
import 'bootstrap-datepicker';
import 'select2';

import utils from 'scripts/lib/utils';
import 'styles/main.scss';

// Globally accessible objects for ease of use in templates and dependent libraries.
kadi.utils = utils;
window.$ = window.jQuery = jQuery;
window.Vue = Vue;

// Global Vue settings.
Vue.options.delimiters = ['{$', '$}']; // For using Vue and Jinja in the same template.

Vue.prototype.$ = Vue.prototype.jQuery = jQuery;
Vue.prototype.kadi = kadi;

// Convenient option to add additional libraries for use in component templates.
Vue.mixin({
  beforeCreate: function() {
    const libs = this.$options.libs;
    if (libs) {
       for (let key in libs) {
         this[key] = libs[key];
       }
    }
  }
});

// All Vue components inside the 'components' directory are registered globally.
const requireComponent = require.context('./components', true, /\.vue$/);

requireComponent.keys().forEach(fileName => {
  const componentConfig = requireComponent(fileName);
  const componentName = fileName.split('/').pop().replace(/\.\w+$/, '');
  Vue.component(componentName, componentConfig.default);
});

// Global jQuery settings, might need to be overridden for certain requests.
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
