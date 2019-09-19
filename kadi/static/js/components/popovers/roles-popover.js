Vue.component('roles-popover', {
  props: {
    roles: Array
  },
  template: `
    <popover-toggle title="Role permissions"
                    toggle-class="btn btn-light"
                    width="350px"
                    v-if="roles.length > 0">

      <template v-slot:toggle>
        <i class="fa fa-info-circle"></i>
        Role permissions
      </template>

      <template v-slot:content>
        <div v-for="(role, index) in roles">
          <strong>{$ kadi.capitalize(role.name) $}</strong>

          <br>

          <div class="row" v-for="action in role.permissions">
            <div class="col-lg-4">{$ action.action $}</div>
            <div class="col-lg-8">
              <small>{$ action.description $}</small>
            </div>
          </div>

          <hr v-if="index < roles.length - 1">
        </div>
      </template>

    </popover-toggle>
  `
});
