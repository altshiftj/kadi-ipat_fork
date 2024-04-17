<!-- Copyright 2024 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <div>
    <div class="mt-1 mb-2">
      <a target="_blank"
         rel="noopener noreferrer"
         class="btn btn-sm btn-primary"
         :class="{disabled: !template}"
         :href="newRecordEndpoint">
        {{ $t('Create new Record') }}
      </a>
    </div>

    <div class="w-100">
      <resource-view :title="$t('Records')"
                     :placeholder="$t('No records')"
                     :endpoint="recordsEndpoint"
                     :show-description="false"
                     :enable-filter="false">
      </resource-view>
    </div>
  </div>
</template>

<script>
import dashboardPanelMixin from 'scripts/components/mixins/dashboard-panel-mixin';

export default {
  mixins: [dashboardPanelMixin],
  computed: {
    template() {
      return this.settings.template;
    },
    queryString() {
      return this.settings.queryString;
    },
    newRecordEndpoint() {
      if (!this.template) {
        return null;
      }

      const url = new URL(this.endpoints.newRecord);

      const params = new URLSearchParams(url.search);
      params.append('template', this.template.id);

      url.search = params;
      return url.toString();
    },
    recordsEndpoint() {
      const url = new URL(this.endpoints.records);

      const params = new URLSearchParams(url.search);

      const searchParams = new URLSearchParams(this.queryString);

      for (const param of searchParams) {
        params.append(param[0], param[1]);
      }

      url.search = params;
      return url.toString();
    },
  },
};
</script>
