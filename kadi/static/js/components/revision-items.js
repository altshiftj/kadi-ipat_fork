Vue.component('revision-items', {
  data: function() {
    return {
      revisions: [],
      total: 0,
      initialized:false
    }
  },
  props: {
    endpoint: String,
    perPage: {
      type: Number,
      default: 10
    }
  },
  mounted: function() {
    $.ajax({
      url: this.endpoint,
      data: {per_page: this.perPage}
    })
    .done(data => {
      this.revisions = data.items;
      this.total = data._pagination.total_items;
      this.initialized = true;
    })
    .fail(xhr => this.$emit('error', 'Error loading revisions.', xhr));
  },
  template: `
    <div>
      <div v-for="revision in revisions">
        <p v-if="revision.revision.user !== null">
          <slot name="icon" v-bind:revision="revision">
            <span class="fa-stack" v-if="revision.revision.transaction_type === 'create'">
              <i class="fa fa-circle fa-stack-2x text-success"></i>
              <i class="fa fa-sm fa-plus fa-stack-1x text-white"></i>
            </span>
            <span v-if="revision.revision.transaction_type === 'update'">
              <span class="fa-stack" v-if="revision.data.state === 'active'">
                <i class="fa fa-circle fa-stack-2x text-primary"></i>
                <i class="fa fa-sm fa-pen fa-stack-1x text-white"></i>
              </span>
              <span class="fa-stack" v-if="revision.data.state === 'deleted'">
                <i class="fa fa-circle fa-stack-2x text-danger"></i>
                <i class="fa fa-sm fa-trash fa-stack-1x text-white"></i>
              </span>
            </span>
          </slot>

          <slot name="user" v-bind:revision="revision">
            <identity-popover :title="revision.revision.user.identity.title"
                              :identifier="revision.revision.user.identity.identifier"
                              :type="revision.revision.user.identity.identity_name"
                              :url="revision.revision.user._links.view"
                              :image="revision.revision.user._links.image"
                              v-if="revision.revision.user">
            </identity-popover>
            <em v-if="!revision.revision.user">User</em>
          </slot>

          <slot name="text" v-bind:revision="revision">
            <span v-if="revision.revision.transaction_type === 'create'">created</span>
            <span v-if="revision.revision.transaction_type === 'update'">
              <span v-if="revision.data.state === 'active'">updated</span>
              <span v-if="revision.data.state === 'deleted'">deleted</span>
            </span>

            <a :href="revision._links.view">
              <strong>{$ revision.data.title $}</strong>
            </a>
          </slot>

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
                          :per-page="perPage"
                          v-if="initialized"
                          @update-data="revisions = $event.items">
      </dynamic-pagination>
    </div>
  `
});
