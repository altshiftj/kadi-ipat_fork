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

new Vue({
  el: '#vm',
  data: {
    token: kadi.js_resources.token,
    tokens: [],
    scopes: {},
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.initialized = true;
      this.tokens = data.items;
      this.total = data._pagination.total_items;
    },
    removeToken: function(token) {
      if (!confirm(i18n.t('removeWarning', {identifier: token.name}))) {
        return;
      }

      this.$set(token, 'disabled', true);
      $.ajax({
        url: token._actions.remove,
        method: 'DELETE',
      })
      .done(() => {
        this.$refs.pagination.updateData();
        kadi.alert('Access token removed successfully.', {type: 'success'});
      })
      .fail(xhr => {
        kadi.alert('Error removing access token.', {xhr});
        token.disabled = false;
      });
    },
    checkAllScopes: function(model, e) {
      for (action in this.scopes[model]) {
        this.scopes[model][action].checked = e.target.checked;
      }
    },
    allScopesChecked: function(model) {
      for (action in this.scopes[model]) {
        if (!this.scopes[model][action].checked) {
          return false;
        }
      }
      return true;
    }
  },
  mounted: function() {
    const access_token_scopes = kadi.js_resources.access_token_scopes;
    const current_scopes = kadi.js_resources.current_scopes;
    const scopes = {};

    for (model in access_token_scopes) {
      scopes[model] = {};

      access_token_scopes[model].forEach(action => {
        let checked = false;
        if (current_scopes.includes(`${model}.${action}`)) {
          checked = true;
        }
        scopes[model][action] = {checked};
      });
    }
    this.scopes = scopes;
  }
});
