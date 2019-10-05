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
    $.ajax(this.endpoint)
    .done(data => {
      // Filter out entries that are not relevant.
      for (let item of data) {
        // If the object is the same as our object, add everything.
        if (item.object === this.object) {
          this.data.push(item);
        // Else add all of the mapped actions of each permission that relate to our object (if any).
        } else {
          let addItem = false;
          let newItem = {
            object: item.object,
            permissions: []
          };

          for (let permission of item.permissions) {
            for (let mappedPermission of permission.mapping) {
              if (mappedPermission.object == this.object) {

                if (!newItem.permissions.includes(permission)) {
                  newItem.permissions.push({
                    action: permission.action,
                    mapping: []
                  });
                }

                newItem.permissions[newItem.permissions.length - 1].mapping.push(mappedPermission);
                addItem = true;
              }
            }
          }

          if (addItem) {
            this.data.push(newItem);
          }
        }
      }
    })
    .fail(xhr => kadi.alerts.alert('Error loading inherited actions.', {xhr: xhr}));
  },
  template: `
    <popover-toggle title="Object permission inheritance"
                    toggle-class="btn btn-light"
                    width="450px"
                    v-if="data.length > 0">

      <template v-slot:toggle>
        <i class="fa fa-info-circle"></i>
        Inherited permissions
      </template>

      <template v-slot:content>
        <div v-for="(item, index) in data">
          <div class="mb-2">
            Users or groups have the following permissions
            <span v-if="item.object === object">for this</span>
            <span v-if="item.object !== object">in a linked</span>
            <strong>{$ kadi.capitalize(item.object) $}:</strong>
          </div>

          <div v-for="permission in item.permissions">
            <strong>{$ permission.action.name $}</strong>
            <small>({$ permission.action.description $})</small>

            <ul>
              <li v-for="action in permission.mapping">
                if they have permission <strong>{$ action.action $}</strong>
                <span v-if="action.object === object">for this</span>
                <span v-if="action.object !== object">in a linked</span>
                <strong>{$ kadi.capitalize(action.object) $}.</strong>
              </li>
            </ul>
          </div>

          <hr v-if="index < data.length - 1">
        </div>
      </template>

    </popover-toggle>
  `
});
