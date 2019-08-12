Vue.component('object-links', {
  data: function() {
    return {
      objects: [],
      filteredObjects: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    id: String,
    title: String,
    placeholder: String,
    endpoint: String,
    collapsed: {
      type: Boolean,
      default: false
    },
    perPage: {
      type: Number,
      default: 10
    }
  },
  methods: {
    removeLink: function(object) {
      $.ajax({
        url: object._actions.remove_link,
        method: 'DELETE'
      }).done(() => {
        kadi.removeFromList(this.objects, object);
      }).fail(xhr => this.$emit('error', 'Error removing link.', xhr));
    }
  },
  computed: {
    paginatedObjects: function() {
      return kadi.paginateList(this.filteredObjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint).done(data => {
      this.objects = data;
      this.initialized = true;
    }).fail(xhr => this.$emit('error', 'Error loading resources.', xhr));
  },
  template: `
    <div>
      <collapse-item :id="id + '-collapse'"
                     :collapsed="collapsed"
                     @collapse-item="$('#' + $event).collapse('toggle')">
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ objects.length $}</span>
      </collapse-item>

      <div class="collapse mt-2" :id="id + '-collapse'" :class="{'show': !collapsed}">
        <ul class="list-group mb-3" v-if="objects.length > 0">
          <li class="list-group-item py-1" v-for="object in paginatedObjects">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <a :href="object._links.view" target="_blank">
                  <strong>
                    <small>
                      <i class="fa pr-1"
                         :class="{'fa-lock': object.visibility === 'private',
                                  'fa-lock-open': object.visibility === 'public'}">
                      </i>
                    </small>
                    {$ object.title $}
                  </strong>
                  @{$ object.identifier $}
                </a>
              </div>
              <button type="button"
                      class="btn btn-sm btn-light"
                      @click="kadi.confirm(\`Are you sure you want to remove '\${object.title}'?\`, removeLink,
                                           object)">
                <i class="fa fa-trash"></i>
              </button>
            </div>
          </li>
        </ul>

        <em class="text-muted" v-if="objects.length === 0 && initialized">{$ placeholder $}</em>

        <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

        <list-control :list="objects"
                      :paginated-list="filteredObjects"
                      :filter-props="['title', 'identifier']"
                      @update-page="page = $event"
                      @filter-items="filteredObjects = $event">
        </list-control>
      </div>
    </div>
  `
});
