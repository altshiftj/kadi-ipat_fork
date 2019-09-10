Vue.component('revision-info', {
  data: function() {
    return {
      revision: null,
      initialized: false,
    }
  },
  props: {
    endpoint: String
  },
  computed: {
    classes: function() {
      if (this.revision._links.view_object && !this.revision.revision.use) {
        return 'col-lg-8';
      }
      return 'col-lg-10';
    }
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      this.revision = data;
      this.initialized = true;
    })
    .fail(xhr => kadi.alerts.alert('Error loading revision.', {xhr: xhr}));
  },
  template: `
    <div>
      <div v-if="initialized">

        <div class="row mb-2" v-if="revision.revision.user">
          <span class="col-lg-2">User</span>
          <div :class="{'col-lg-8': revision._links.view_object, 'col-lg-10': !revision._links.view_object}">
            <identity-popover :title="revision.revision.user.identity.title"
                              :identifier="revision.revision.user.identity.identifier"
                              :type="revision.revision.user.identity.identity_name"
                              :url="revision.revision.user._links.view"
                              :image="revision.revision.user._links.image">
            </identity-popover>
          </div>
          <div class="col-lg-2 d-flex justify-content-end" v-if="revision._links.view_object">
            <a class="btn btn-sm btn-light" :href="revision._links.view_object">View object</a>
          </div>
        </div>

        <div class="row">
          <span class="col-lg-2">Object ID</span>
          <div :class="classes">{$ revision.object_id $}</div>
          <div class="col-lg-2 d-flex justify-content-end" v-if="revision._links.view_object
                                                                 && !revision.revision.user">
            <a class="btn btn-sm btn-light" :href="revision._links.view_object">View object</a>
          </div>
        </div>

        <div class="row mt-2">
          <span class="col-lg-2">Transaction type</span>
          <span class="col-lg-10">{$ revision.revision.transaction_type $}</span>
        </div>

        <div class="row mt-2">
          <span class="col-lg-2">Timestamp</span>
          <div class="col-lg-10">
            {$ moment.utc(revision.revision.timestamp).format('MMMM D, YYYY HH:mm:ss') $}
            <br>
            <small class="text-muted">
              (<from-now :timestamp="revision.revision.timestamp"></from-now>)
            </small>
          </div>
        </div>

        <hr>

        <div v-for="(value, prop) in revision.data">
          <div class="row" >
            <span class="col-lg-2">{$ kadi.capitalize(prop) $}</span>
            <div class="col-lg-10 diff-delete" v-if="revision.diff[prop]">
              <pre class="ws mono crossed inline"
                   v-if="revision.diff[prop]['prev']">{$ revision.diff[prop]['prev'] $}</pre>
              <pre class="ws mono inline crossed text-muted" v-if="!revision.diff[prop]['prev']">null</pre>
            </div>
            <div class="col-lg-10" v-if="!revision.diff[prop]">
              <pre class="ws mono inline">{$ value $}</pre>
            </div>
          </div>

          <div class="row" v-if="revision.diff[prop]">
            <span class="col-lg-2">&nbsp;</span>
            <div class="col-lg-10 diff-add">
              <pre class="ws mono inline">{$ revision.diff[prop]['new'] $}</pre>
            </div>
          </div>

          <br>
        </div>

      </div>

      <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    </div>
  `
});
