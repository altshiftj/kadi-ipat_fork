/* Copyright 2022 Karlsruhe Institute of Technology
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

Vue.component('InfluxdbField', {
  data() {
    return {
      dbs: [],
    };
  },
  props: {
    field: Object,
    influxdbs: Object,
  },
  computed: {
    serializedLayout() {
      return JSON.stringify(this.dbs.filter((db) => db.token));
    },
  },
  methods: {
    deepClone(obj) {
      return JSON.parse(JSON.stringify(obj));
    },
  },
  mounted() {
    const fieldData = this.field.data || [];

    this.dbs = this.deepClone(fieldData);

    const configuredDbs = new Set(fieldData.map((db) => db.name));

    // Merge available and configured db's.
    Object.entries(this.influxdbs).forEach(([name, db]) => {
      if (!configuredDbs.has(name)) {
        this.dbs.push({name, title: db.title});
      }
    });

    this.dbs.sort((a, b) => ((a.title > b.title) ? 1 : ((b.title > a.title) ? -1 : 0)));
  },
  template: `
      <div>
        <ul class="list-group mb-3">
          <li class="list-group-item py-2 bg-light">
            <div class="row align-items-center">
              <div class="col-md-6">Name</div>
              <div class="col-md-6">Token</div>
            </div>
          </li>

          <li class="list-group-item" v-for="db in dbs" :key="db.name">
            <div class="row align-items-center mb-2">
              <div class="col-md-6 mb-2 mb-md-0">
                <div>
                    {$ db.title $}
                </div>
                <div>
                  <small v-if="influxdbs[db.name]">
                    {$ influxdbs[db.name].query_endpoint $}
                  </small>
                  <small v-else class="text-danger">
                    <i class="fa-solid fa-triangle-exclamation"></i>
                    {$ $t('Database disabled.') $}
                  </small>
                </div>
              </div>
              <div class="col-md-6 mb-2 mb-md-0">
                <input
                  class="form-control form-control-sm"
                  type="password"
                  v-model="db.token"/>
              </div>
            </div>
          </li>
        </ul>

        <input type="hidden" :name="field.name" :value="serializedLayout">
      </div>
  `,
});
