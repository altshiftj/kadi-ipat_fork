Vue.component('inherited-actions-popover', {
  data: function() {
    return {
      data: []
    }
  },
  props: {
    endpoint: String,
    object: String
  },
  mounted: function() {
    // Only include the relevant actions.
    $.ajax(this.endpoint)
    .done(data => {
      for (let object of data) {
        if (object.object === this.object) {
          this.data.push(object);
        } else {
          let objectAdded = false;
          for (let permission of object.permissions) {
            for (let action of permission.mapping) {
              if (action.object == this.object) {
                this.data.push(object);
                objectAdded = true;
                break;
              }
            }
            if (objectAdded) break;
          }
        }
      }
    })
    .fail(xhr => kadi.alerts.alert('Error loading inherited actions.', {xhr: xhr, type: 'danger'}));
  },
  template: `
    <popover-toggle title="Object permission inheritance"
                    toggle-class="btn btn-light text-muted"
                    v-if="data.length > 0">

      <template v-slot:toggle>
        <i class="fa fa-info-circle"></i>
        Inherited permissions
      </template>

      <template v-slot:content>
        <div v-for="(object, index) in data">
          <p class="mb-0">
            <strong>{$ kadi.capitalize(object.object) $}</strong>
          </p>

          <br>

          <div v-for="(permission, index) in object.permissions">
            <div class="ml-3">
              can
              <strong>{$ kadi.capitalize(permission.action.name) $}</strong>
              <small>({$ permission.action.description $})</small>
            </div>

            <div v-for="action in permission.mapping">
              <div class="ml-5">
                if
                <strong>{$ kadi.capitalize(action.action) $}</strong>
                permission in linked
                <strong>{$ kadi.capitalize(action.object) $}</strong>
              </div>
            </div>

            <br v-if="index < object.permissions.length - 1">
          </div>

          <hr v-if="index < data.length - 1">
        </div>
      </template>

    </popover-toggle>
  `
});
