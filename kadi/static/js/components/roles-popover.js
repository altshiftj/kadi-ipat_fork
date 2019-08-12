Vue.component('roles-popover', {
  props: {
    roles: Array
  },
  template: `
    <popover-toggle title="Role permissions"
                    toggle-class="btn btn-light text-muted"
                    v-if="roles.length > 0">

      <template v-slot:toggle>
        <i class="fa fa-info-circle"></i>
        Role permissions
      </template>

      <template v-slot:content>
        <div v-for="(role, index) in roles">
          <p class="mb-0">
            <strong>{$ kadi.capitalize(role.name) $}</strong>
          </p>

          <div class="row" v-for="action in role.permissions">
            <div class="col-lg-5">{$ kadi.capitalize(action.action) $}</div>
            <div class="col-lg-7">
              <small>{$ action.description $}</small>
            </div>
          </div>

          <hr v-if="index < roles.length - 1">
        </div>
      </template>

    </popover-toggle>
  `
});
