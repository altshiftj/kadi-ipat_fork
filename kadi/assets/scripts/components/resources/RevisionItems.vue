<!-- Copyright 2020 Karlsruhe Institute of Technology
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
    <div v-for="revision in revisions">
      <p>
        <span v-if="revision.data.state === activeState">
          <span v-if="revision.diff.state">
            <span v-if="revision.diff.state.prev === null">
              <span class="fa-stack">
                <i class="fa fa-circle fa-stack-2x text-success"></i>
                <i class="fa fa-sm fa-plus fa-stack-1x text-white"></i>
              </span>
            </span>

            <span v-else>
              <span class="fa-stack">
                <i class="fa fa-circle fa-stack-2x text-info"></i>
                <i class="fa fa-sm fa-trash-restore fa-stack-1x text-white"></i>
              </span>
            </span>
          </span>

          <span v-if="!revision.diff.state">
            <span class="fa-stack">
              <i class="fa fa-circle fa-stack-2x text-primary"></i>
              <i class="fa fa-sm fa-pen fa-stack-1x text-white"></i>
            </span>
          </span>
        </span>

        <span v-if="revision.data.state === deletedState">
          <span class="fa-stack">
            <i class="fa fa-circle fa-stack-2x text-danger"></i>
            <i class="fa fa-sm fa-trash fa-stack-1x text-white"></i>
          </span>
        </span>

        <identity-popover :user="revision.revision.user"></identity-popover>

        <span v-if="revision.data.state === activeState">
          <span v-if="revision.diff.state">
            <span v-if="revision.diff.state.prev === null">created</span>
            <span v-else>restored</span>
          </span>

          <span v-if="!revision.diff.state">updated</span>
        </span>

        <span v-if="revision.data.state === deletedState">deleted</span>

        <a :href="revision._links.view">
          <slot :revision="revision">
            <strong>{{ revision.data.title }}</strong>
          </slot>
        </a>

        <small class="text-muted ml-1">
          <from-now :timestamp="revision.revision.timestamp"></from-now>
        </small>
      </p>
    </div>

    <em class="text-muted" v-if="initialized && revisions.length === 0">No revisions.</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <dynamic-pagination class="mt-4"
                        :endpoint="endpoint"
                        :args="{_internal: true}"
                        :total="total"
                        :per-page="10"
                        @update-data="updateData">
    </dynamic-pagination>
  </div>
</template>

<script>
  export default {
    data: function() {
      return {
        revisions: [],
        total: 0,
        initialized: false
      }
    },
    props: {
      endpoint: String,
      activeState: {
        type: String,
        default: 'active',
      },
      deletedState: {
        type: String,
        default: 'deleted',
      }
    },
    methods: {
      updateData: function(data) {
        this.initialized = true;
        this.revisions = data.items;
        this.total = data._pagination.total_items;
      }
    }
  }
</script>
