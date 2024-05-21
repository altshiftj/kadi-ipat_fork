/* Copyright 2020 Karlsruhe Institute of Technology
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

import path from 'path';
import url from 'url';

import {CleanWebpackPlugin} from 'clean-webpack-plugin';
import MiniCssExtractPlugin from 'mini-css-extract-plugin';
import VueLoaderPlugin from 'vue-loader/lib/plugin.js';
import {globSync} from 'glob';

const dirname = path.dirname(url.fileURLToPath(import.meta.url));
const scriptsDir = 'kadi/assets/scripts/';
const entryPoints = {main: `${scriptsDir}main.js`};

globSync(`${scriptsDir}app/**/*.js`).forEach((fileName) => {
  entryPoints[fileName.substring(scriptsDir.length, fileName.length - 3)] = fileName;
});

function sourceMapFilename(info, fallback = false) {
  let absPath = info.absoluteResourcePath;
  // Manually try to bend some incorrect paths into shape.
  absPath = absPath.replace('ignored|', '').replace('|.', '');
  return `webpack:///${path.relative(dirname, absPath)}${fallback ? info.hash : ''}`;
}

export default {
  devtool: 'source-map',
  entry: entryPoints,
  optimization: {
    splitChunks: {
      chunks() {
        return false;
      },
    },
  },
  output: {
    chunkFilename: 'chunks/[name]-[contenthash].js',
    devtoolFallbackModuleFilenameTemplate: (info) => sourceMapFilename(info, true),
    devtoolModuleFilenameTemplate: (info) => sourceMapFilename(info),
    hashDigestLength: 32,
    hashFunction: 'md5',
    path: path.join(dirname, 'kadi/static/dist'),
  },
  module: {
    rules: [
      {
        test: /\.vue$/,
        loader: 'vue-loader',
      },
      {
        test: /\.css$/,
        use: [
          'vue-style-loader',
          {loader: 'css-loader', options: {esModule: false}},
          'postcss-loader',
        ],
      },
      {
        test: /\.scss$/,
        use: [
          'vue-style-loader',
          {loader: 'css-loader', options: {esModule: false}},
          'postcss-loader',
          'sass-loader',
        ],
      },
      {
        test: /\/styles\/main\.scss$/,
        use: [
          MiniCssExtractPlugin.loader,
          {loader: 'css-loader', options: {esModule: false}},
          'postcss-loader',
          'resolve-url-loader',
          'sass-loader',
        ],
      },
      {
        test: /fa-.*\.(ttf|woff2)$/,
        type: 'asset/resource',
        generator: {
          filename: 'fonts/[name]-v6.5.2[ext]',
        },
      },
      {
        test: /lato-.*\.woff2?$/,
        type: 'asset/resource',
        generator: {
          filename: 'fonts/[name]-v3.0.0[ext]',
        },
      },
      {
        test: /KaTeX_.*\.(ttf|woff2?)$/,
        type: 'asset/resource',
        generator: {
          filename: 'fonts/[name]-v0.16.10[ext]',
        },
      },
    ],
  },
  performance: {
    hints: false,
  },
  plugins: [
    new CleanWebpackPlugin({
      cleanAfterEveryBuildPatterns: ['!fonts/**/*'],
    }),
    new MiniCssExtractPlugin({
      filename: '[name].css',
    }),
    new VueLoaderPlugin(),
  ],
  resolve: {
    alias: {
      vue: 'vue/dist/vue.esm.js',
    },
    modules: ['.', './node_modules'],
  },
};
